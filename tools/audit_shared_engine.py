"""Inventory the pinned legacy engine for review; never assign C coverage.

Requires pycparser for the optional research command, not for production builds.
Input is native Watcom /pl preprocessor text and its original input manifest.
The normalized analysis view must never be compiled or used as production C.
"""
import argparse
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

import qualify_shared_engine as qualification

LINE = re.compile(r'^\s*#line\s+(\d+)\s+"([^"]+)"\s*$')
TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|/\*.*?\*/|//[^\n]*|'
                   r'\b__based\s*\(\s*void\s*\)|:>|\b[A-Za-z_]\w*\b', re.S)
QUALIFIERS = {'__far', '__near', '__huge', '__cdecl', '__pascal', '__interrupt',
              '__export', '__loadds', '__saveregs', 'interrupt'}
ARITHMETIC = {'+', '-', '*', '/', '%', '<<', '>>'}


def location(file, line, column=1):
    return dict(file=file.replace('\\', '/').removeprefix('./'), line=line, column=column)


def analysis_view(raw):
    """Account for every removed extension; coordinates follow native #line.

    These adapters only permit syntax inventory. In particular, a comma in the
    view does not model segmented pointers, nor does stripping aux model its ABI.
    """
    text = raw.decode('latin1').replace('\r\n', '\n')
    if not any(LINE.fullmatch(v) for v in text.splitlines()):
        raise ValueError('Native #line markers are required')
    lines = text.splitlines(keepends=True)
    coordinates, pragmas, edits, offsets = [], [], [], []
    file, line, offset, active = '<unmapped>', 1, 0, None
    for i, value in enumerate(lines):
        offsets.append(offset)
        offset += len(value)
        coordinates.append(location(file, line))
        marker = LINE.fullmatch(value.rstrip('\n'))
        if marker:
            line, file = int(marker[1]), marker[2]
            # A Watcom marker can occur inside a continued pragma. It neither
            # terminates the pragma nor belongs to its instruction text.
            continue
        if re.match(r'^\s*#pragma(?:\s|$)', value):
            if active is not None:
                raise ValueError('Nested continued pragma')
            active = dict(location=location(file, line), text='')
            pragmas.append(active)
        if active is not None:
            active['text'] += value
            lines[i] = ''.join('\n' if c == '\n' else ' ' for c in value)
            if not value.rstrip('\n').rstrip().endswith('\\'):
                active = None
        elif value.lstrip().startswith('#'):
            raise ValueError('Unrecognized preprocessor directive: ' + value.strip())
        line += 1
    if active is not None:
        raise ValueError('Unterminated continued pragma')
    text = ''.join(lines)
    saw_segment = False

    def adapt(match):
        nonlocal saw_segment
        token = match[0]
        if token == '__segment':
            saw_segment = True
        if token in QUALIFIERS:
            kind, replacement = 'removed_qualifier', ' ' * len(token)
        elif re.fullmatch(r'__based\s*\(\s*void\s*\)', token):
            kind = 'removed_based_void'
            replacement = ''.join('\n' if c == '\n' else ' ' for c in token)
        elif token == ':>':
            kind, replacement = 'segmented_pointer_syntax_only', ', '
        else:
            return token
        i = bisect_right(offsets, match.start()) - 1
        loc = dict(coordinates[i], column=match.start() - offsets[i] + 1)
        edits.append(dict(kind=kind, location=loc, original=token, replacement=replacement))
        return replacement

    text = TOKEN.sub(adapt, text)
    implicit = re.compile(r'(?m)^\(\s+\*oldstereohandler\)\(\);')
    def implicit_int(match):
        i = bisect_right(offsets, match.start()) - 1
        edits.append(dict(kind='implicit_int_declaration', location=coordinates[i],
                          original=match[0], replacement='int ' + match[0]))
        return 'int ' + match[0]
    text = implicit.sub(implicit_int, text)
    if saw_segment:
        text = 'typedef unsigned short __segment;\n' + text
        edits.append(dict(kind='analysis_only_segment_typedef',
                          warning='Placeholder type; does not qualify width, pointer semantics or ABI.'))
    for pragma in pragmas:
        match = re.match(r'\s*#pragma\s+(\w+)(?:\s+(\w+))?', pragma['text'])
        pragma['kind'] = match[1] if match else 'unknown'
        if match and match[1] == 'aux' and match[2]:
            pragma['name'] = match[2]
        pragma['sha256'] = sha256(pragma['text'].encode('latin1')).hexdigest()
        pragma['review_status'] = 'unreviewed'
    return text, pragmas, edits


def inventory(raw):
    try:
        import pycparser
        from pycparser import c_ast, c_parser, c_generator
    except ImportError as error:
        raise RuntimeError('Optional research dependency required: pycparser') from error
    text, pragmas, edits = analysis_view(raw)
    tree = c_parser.CParser().parse(text, filename='analysis-only')
    generator = c_generator.CGenerator()
    functions, operations, aux_uses = [], [], []
    aux_names = {p['name'] for p in pragmas if p['kind'] == 'aux' and 'name' in p}

    class Visitor(c_ast.NodeVisitor):
        current = '<global>'
        def visit_FuncDef(self, node):
            self.current = node.decl.name
            functions.append(dict(name=self.current, location=coord(node.decl.coord),
                                  review_status='unreviewed'))
            self.generic_visit(node)
            self.current = '<global>'
        def add(self, node, kind, operator=None):
            row = dict(function=self.current, location=coord(node.coord), kind=kind,
                       expression=generator.visit(node), review_status='unreviewed')
            if operator is not None:
                row['operator'] = operator
            operations.append(row)
        def visit_BinaryOp(self, node):
            if node.op in ARITHMETIC:
                self.add(node, 'binary_arithmetic', node.op)
            self.generic_visit(node)
        def visit_Assignment(self, node):
            if node.op != '=':
                self.add(node, 'compound_assignment', node.op)
            self.generic_visit(node)
        def visit_UnaryOp(self, node):
            if node.op in ('-', 'p++', 'p--', '++', '--'):
                self.add(node, 'unary_arithmetic', node.op)
            elif node.op in ('*', '&'):
                self.add(node, 'pointer_operation', node.op)
            self.generic_visit(node)
        def visit_ArrayRef(self, node):
            self.add(node, 'array_access')
            self.generic_visit(node)
        def visit_Cast(self, node):
            self.add(node, 'cast')
            self.generic_visit(node)
        def visit_FuncCall(self, node):
            self.add(node, 'call')
            if isinstance(node.name, c_ast.ID):
                if node.name.name in aux_names:
                    aux_uses.append(dict(name=node.name.name, kind='direct_call',
                                         function=self.current, location=coord(node.name.coord)))
            else:
                self.visit(node.name)
            if node.args:
                self.visit(node.args)
        def visit_ID(self, node):
            if node.name in aux_names:
                aux_uses.append(dict(name=node.name, kind='noncall_identifier',
                                     function=self.current, location=coord(node.coord)))

    def coord(value):
        return location(value.file, value.line, value.column) if value else None
    Visitor().visit(tree)
    kinds = Counter(row['kind'] for row in operations)
    binary = Counter(row['operator'] for row in operations if row['kind'] == 'binary_arithmetic')
    for function in functions:
        function['operations'] = dict(sorted(Counter(
            row['kind'] for row in operations if row['function'] == function['name']).items()))
    return dict(schema=1, production_replacement=False, c_coverage_credit=0,
                review_status='unreviewed', parser=dict(name='pycparser', version=pycparser.__version__),
                limitations=[
                    'Syntax inventory only: no signedness, bounds, path, range or ABI proof.',
                    'Only the active native preprocessing configuration is inventoried.',
                    'Operations may overlap or be valid; counts are not defect counts.',
                    'Pragmas include unused declarations; counts are not emitted assembly bytes.',
                    'The adapted view is analysis-only and must never be compiled.',
                ],
                raw_preprocessed_sha256=sha256(raw).hexdigest(),
                analysis_view_sha256=sha256(text.encode('latin1')).hexdigest(),
                summary=dict(functions=len(functions), functions_by_file=dict(sorted(Counter(
                    f['location']['file'] for f in functions).items())),
                    operations_by_kind=dict(sorted(kinds.items())),
                    binary_arithmetic_by_operator=dict(sorted(binary.items())),
                    pragmas_by_kind=dict(sorted(Counter(p['kind'] for p in pragmas).items())),
                    adapters_by_kind=dict(sorted(Counter(e['kind'] for e in edits).items()))),
                functions=functions, operations=operations, pragmas=pragmas, analysis_adapters=edits,
                aux_identifier_uses=aux_uses)


def verified_inventory(preprocessed, manifest):
    manifest_bytes = manifest.read_bytes()
    inputs = json.loads(manifest_bytes)
    root = preprocessed.parent.resolve()
    if not inputs.get('files'):
        raise ValueError('Missing original preprocessing input snapshot')
    for name, expected in inputs['files'].items():
        path = (root / name).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError('Invalid or missing staged input: ' + name)
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError('Changed staged input: ' + name)
    qualification.staged_source_inputs(root, inputs)
    if inputs.get('preprocess_flags'):
        qualified = json.loads((root / 'comparison.json').read_text())['preprocessing']
        if qualified['file'].lower() != preprocessed.name.lower() or qualified['sha256'] != sha256(preprocessed.read_bytes()).hexdigest():
            raise ValueError('Preprocessor text differs from the qualified output')
    result = inventory(preprocessed.read_bytes())
    result['provenance'] = dict(source_revision=qualification.REVISION,
                                source_blobs=qualification.SOURCE_BLOBS,
                                original_input_manifest_sha256=sha256(manifest_bytes).hexdigest(),
                                input_files=inputs['files'],
                                auditor_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                                source_configuration='staged_profile' if 'source_seed' in inputs else 'original_upstream',
                                compilation_flags=inputs.get('flags'))
    return result


def aux_line_map(report, line_object, original_engine):
    """Research call-site candidates only; no emitted-byte provenance inferred."""
    from omf_lines import read_line_records
    from omf_sections import read_object
    from shared_engine_safety import apply
    line_object = line_object.resolve()
    manifest_bytes = (line_object.parent / 'inputs.json').read_bytes()
    metadata = json.loads(manifest_bytes)
    if not metadata['flags'].endswith(' /d1'):
        raise ValueError('Only the runtime-matched native /d1 configuration is supported')
    for name, expected in metadata['files'].items():
        path = (line_object.parent / name).resolve()
        if not path.is_relative_to(line_object.parent) or sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError('Changed/escaping line-info input: ' + name)
    pp_inputs = report.get('provenance', {}).get('input_files', {})
    if report.get('provenance', {}).get('source_configuration') == 'staged_profile':
        if (pp_inputs != metadata['files']
                or report['provenance'].get('compilation_flags') != metadata['flags']):
            raise ValueError('Staged preprocessing/line-info profiles differ')
    for name, expected in pp_inputs.items():
        if name != 'engine.c' and name in metadata['files'] and metadata['files'][name] != expected:
            raise ValueError('Preprocessor/line-info inputs differ: ' + name)
    actual = (line_object.parent / 'engine.c').read_bytes()
    if actual == original_engine:
        adapted, changes = original_engine, []
    else:
        adapted, changes = apply(original_engine)
    if actual != adapted:
        raise ValueError('Line-info source is not the pinned current arithmetic candidate')
    if any(r['before'].count('\n') != r['after'].count('\n') for r in changes):
        raise ValueError('Arithmetic changes no longer preserve baseline line coordinates')
    runtime = qualification.compare(line_object)
    blob = line_object.read_bytes()
    lines = read_line_records(blob)
    sections, entries = read_object(blob, include_locals=True)
    definitions = {}
    for function in report['functions']:
        possible = {(segment, offset) for segment, offset, name in entries
                    if name in (function['name'], function['name'] + '_')
                    and sections[segment]['cls'] == 'CODE'}
        if len(possible) == 1:
            definitions[function['name']] = next(iter(possible))
    starts = {}
    for segment, offset in definitions.values():
        starts.setdefault(segment, set()).add(offset)
    ends = {}
    for segment, offsets in starts.items():
        ordered = sorted(offsets)
        for i, offset in enumerate(ordered):
            ends[segment, offset] = ordered[i + 1] if i + 1 < len(ordered) else len(sections[segment]['data'])

    declarations, by_name = [], {}
    for pragma in report['pragmas']:
        if pragma['kind'] != 'aux' or 'name' not in pragma:
            continue
        logical = re.sub(r'\\\n', ' ', pragma['text'])
        rhs = logical.split('=', 1)[1].strip() if '=' in logical else None
        kind = ('register_contract_or_alias' if rhs is None or re.match(r'(?:parm|value|modify)\b', rhs)
                else 'literal_instructions' if rhs.startswith('"') else 'unknown_authored_syntax')
        row = dict(key=f"{pragma['location']['file']}:{pragma['location']['line']}:{pragma['name']}",
                   name=pragma['name'], kind=kind, location=pragma['location'], sha256=pragma['sha256'])
        declarations.append(row)
        by_name.setdefault(row['name'], []).append(row)
    authored = {row['name'] for row in declarations if row['kind'] != 'register_contract_or_alias'}
    functions = {f['name']: f for f in report['functions']}
    sites, noncalls = [], []
    for use in report['aux_identifier_uses']:
        if use['name'] not in authored:
            continue
        if use['kind'] != 'direct_call':
            noncalls.append(use)
            continue
        row = dict(use, declaration_candidates=[d['key'] for d in by_name[use['name']]],
                   candidate_line_offsets=[], review_status='unreviewed')
        function = functions.get(use['function'])
        placement = definitions.get(use['function'])
        if not function or not placement:
            row['line_metadata_status'] = 'missing_function_definition'
        elif function['location']['file'].lower() not in {m.replace('\\', '/').rsplit('/', 1)[-1].lower() for m in lines['modules']}:
            row['line_metadata_status'] = 'included_header_file_not_identified_by_d1'
        else:
            segment, start = placement
            stop = ends[segment, start]
            row['candidate_line_offsets'] = sorted({line['offset'] for line in lines['records']
                if line['segment'] == segment and line['line'] == use['location']['line']
                and start <= line['offset'] < stop})
            row['line_metadata_status'] = ('candidate_offsets_only' if row['candidate_line_offsets']
                                            else 'no_matching_line_record_not_proof_of_absence')
        sites.append(row)
    called = {row['name'] for row in sites}
    summary = dict(aux_occurrences=len(declarations), unique_aux_names=len(by_name),
                   authored_occurrences=sum(d['kind'] != 'register_contract_or_alias' for d in declarations),
                   unique_authored_names=len(authored), direct_called_authored_names=len(called),
                   direct_authored_calls=len(sites), noncall_authored_identifiers=len(noncalls),
                   names_without_direct_call=len(authored - called),
                   line_records=len(lines['records']), mapped_c_functions=len(definitions),
                   line_status_counts=dict(sorted(Counter(s['line_metadata_status'] for s in sites).items())))
    return dict(summary=summary, production_replacement=False, c_coverage_credit=0,
                authored_byte_credit=0, review_status='unreviewed',
                limitations=['Direct AST calls and LINNUM candidates are not emitted-instruction or boundary proofs.',
                             'A missing direct call or line record does not establish that a declaration is un-emitted.',
                             'Included-header function lines are not inferred from the engine module name.',
                             'Every authored site still requires manual full-section byte/fixup review.'],
                declarations=declarations, call_sites=sites, noncall_identifier_uses=noncalls,
                names_without_direct_call=sorted(authored - called),
                duplicate_names=[dict(name=name, declarations=[d['key'] for d in rows],
                                      identical_text=len({d['sha256'] for d in rows}) == 1)
                                 for name, rows in by_name.items() if len(rows) > 1],
                runtime_qualification=runtime,
                provenance=dict(line_object_sha256=sha256(blob).hexdigest(),
                                line_input_manifest_sha256=sha256(manifest_bytes).hexdigest(),
                                line_parser_sha256=sha256((Path(__file__).parent / 'omf_lines.py').read_bytes()).hexdigest()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preprocessed', type=Path, required=True)
    parser.add_argument('--input-manifest', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--line-object', type=Path, help='Runtime-matched native /d1 object for unreviewed aux call-site candidates')
    args = parser.parse_args()
    report = verified_inventory(args.preprocessed.resolve(), args.input_manifest.resolve())
    if args.line_object:
        report['aux_line_map'] = aux_line_map(report, args.line_object.resolve(),
                                             (args.preprocessed.resolve().parent / 'engine.c').read_bytes())
    args.output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(syntax=report['summary'], aux=report.get('aux_line_map', {}).get('summary')), indent=2))


if __name__ == '__main__':
    main()
