"""Recompile pinned historical Build sources and compare complete EPB OMF inputs.

Research only: this does not register C coverage or replace production sections.
Obtain enginerr files from NBlood/Redneck-Rampage-RE at REVISION without
newline conversion. Supply an original Watcom 10.5 H directory separately.
"""
import argparse
from datetime import datetime, timezone
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
import shutil

import restoration_build as rb
from link_omf import INPUTS, link_section, load_module
from omf_fixups import read_externals, read_fixups
from omf_sections import read_object

REVISION = '4109fb04260eaaddf9ccfcd5ef42bcd355b5f353'
SOURCE_BLOBS = {
    'engine.c': '3034afa28fb51f3d54b390dd34ce644f6fe5aaba',
    'build.h': '9446962e445e9d9c868e5238b38d42dd4f515e03',
    'pragmas.h': '54d03efba615a4197b4a47e3ab979244a081f6a3',
    'ves2.h': '4a3ddf06a96c95391cb831c5b4c666e21dccabed',
    'buildlic.txt': '2751ea106870d5acba69071fc0b105b952153c2c',
    'makefile': '21df7bef89b9357acb759bc1f191e92a2cccc8d5',
}
ORIGINAL = '2d2fe08148359770d6f839cfd7919dacfdc83957c5947efb26eca2110b9afee4'
FLAGS = '/4r /s /or /bt=dos /i=.'


def source_inputs(root):
    paths = {p.name.lower(): p for p in root.iterdir() if p.is_file()}
    selected = {}
    for name, expected in SOURCE_BLOBS.items():
        path = paths[name]
        data = path.read_bytes()
        blob = sha1(b'blob ' + str(len(data)).encode('ascii') + b'\0' + data).hexdigest()
        if blob != expected:
            raise ValueError('Unexpected source Git blob: ' + name)
        selected[name] = path
    return selected


def compare(obj):
    manifest = json.loads((INPUTS / 'omf/layout.json').read_text())
    versions = json.loads((INPUTS / 'versions.json').read_text())
    original = load_module(INPUTS / 'omf' / manifest['inputs'][ORIGINAL]['file'], ORIGINAL)
    data = obj.read_bytes()
    sections, publics = read_object(data)
    compiled = sections, publics, read_externals(data), read_fixups(data)
    for label, old, new in zip(('sections', 'publics', 'externals', 'fixups'), original, compiled):
        if old != new:
            raise ValueError('Fresh engine differs in ' + label)
    targets = {}
    for target, version in versions.items():
        rows = [r for r in manifest['targets'][target] if r['sha256'] == ORIGINAL]
        if len(rows) != 3 or sum(r['section'] == 1 for r in rows) != 1:
            raise ValueError('Unexpected engine placements: ' + target)
        targets[target] = []
        for row in rows:
            old = link_section(row, original, version['objects'])
            new = link_section(row, compiled, version['objects'])
            if old != new:
                raise ValueError('Linked bytes or LE tuples differ: ' + target)
            targets[target].append(dict(section=row['section'], address=row['address'],
                                        bytes=len(new[0]), le_sites=len(new[1]),
                                        payload_sha256=sha256(new[0]).hexdigest()))
    return dict(original_sha256=ORIGINAL, compiled_sha256=rb.digest(obj),
                publics=len(publics), externals=len(compiled[2]),
                omf_fixups=len(compiled[3]), targets=targets,
                sections=[dict(name=s['name'], cls=s['cls'], bytes=len(s['data']),
                               sha256=sha256(s['data']).hexdigest()) for s in sections[1:]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, required=True)
    parser.add_argument('--headers', type=Path, required=True)
    parser.add_argument('--build', type=Path)
    parser.add_argument('--defined-arithmetic', action='store_true',
                        help='Apply reviewed research rewrites before full object comparison')
    args = parser.parse_args()
    source = source_inputs(args.sources.resolve())
    headers = args.headers.resolve()
    if not (headers / 'STDIO.H').is_file():
        raise ValueError('Expected the original Watcom H directory')
    build = (args.build or rb.ROOT / 'work/shared-engine' /
             datetime.now(timezone.utc).strftime('compile-%Y%m%dT%H%M%S%fZ')).resolve()
    if not build.is_relative_to((rb.ROOT / 'work').resolve()):
        raise ValueError('Research outputs must stay under checkout work/')
    # A new directory retains each previous source/object/log/provenance snapshot.
    build.mkdir(parents=True, exist_ok=False)
    shutil.copytree(headers, build, dirs_exist_ok=True)
    for name, path in source.items():
        shutil.copy2(path, build / name)
    changes = []
    if args.defined_arithmetic:
        from shared_engine_safety import apply
        engine = build / 'engine.c'
        adapted, changes = apply(engine.read_bytes())
        engine.write_bytes(adapted)
    compiler = rb.TOOLS / 'inputs/watcom/binw'
    dosbox = rb.TOOLS / 'inputs/dosbox-staging/dosbox.exe'
    identity = rb.tool_identity(compiler, dosbox, '105')
    for name in ('wcc386.exe', 'w32run.exe'):
        shutil.copy2(compiler / name, build / name)
    files = {p.relative_to(build).as_posix(): rb.digest(p)
             for p in build.rglob('*') if p.is_file()}
    provenance = dict(revision=REVISION, source_blobs=SOURCE_BLOBS, tools=identity,
                      flags=FLAGS, files=files, driver_sha256=rb.digest(__file__),
                      semantic_changes=changes)
    if changes:
        provenance['safety_adapter_sha256'] = rb.digest(rb.TOOLS / 'shared_engine_safety.py')
    rb.write_json(build / 'inputs.json', provenance)
    rb.run_compiler_batch(build, [rb.Unit('engine', 'engine', FLAGS)], dosbox)
    log = (build / 'engine.log').read_text(errors='replace')
    if re.search(r'\bError!', log) or not re.search(r',\s*0 errors', log):
        raise ValueError('Compiler diagnostics failed: ' + str(build / 'engine.log'))
    if any(rb.digest(build / name) != digest for name, digest in files.items()):
        raise ValueError('Compiler inputs changed during qualification')
    report = compare(build / 'engine.obj')
    report.update(observed_utc=datetime.now(timezone.utc).isoformat(),
                  compiler_log_sha256=rb.digest(build / 'engine.log'),
                  inputs_sha256=rb.digest(build / 'inputs.json'),
                  production_replacement=False, c_coverage_credit=0,
                  semantic_changes=changes, semantic_review_complete=False)
    rb.write_json(build / 'comparison.json', report)
    print(json.dumps(dict(build=str(build), **report), indent=2))


if __name__ == '__main__':
    main()
