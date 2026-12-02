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
    functions, operations = [], []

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
            self.generic_visit(node)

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
                functions=functions, operations=operations, pragmas=pragmas, analysis_adapters=edits)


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
    qualification.source_inputs(root)
    result = inventory(preprocessed.read_bytes())
    result['provenance'] = dict(source_revision=qualification.REVISION,
                                source_blobs=qualification.SOURCE_BLOBS,
                                original_input_manifest_sha256=sha256(manifest_bytes).hexdigest(),
                                input_files=inputs['files'],
                                auditor_sha256=sha256(Path(__file__).read_bytes()).hexdigest())
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preprocessed', type=Path, required=True)
    parser.add_argument('--input-manifest', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = verified_inventory(args.preprocessed.resolve(), args.input_manifest.resolve())
    args.output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report['summary'], indent=2))


if __name__ == '__main__':
    main()
