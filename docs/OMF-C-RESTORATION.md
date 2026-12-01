# Historical OMF sections restored in C

The production linker can replace a complete pinned CODE section with a freshly compiled C section. Original OMF files, their input hashes and all other sections remain unchanged. Both EPB releases must still pass the pinned whole-file sizes and SHA-256 values, including LE relocation serialization. This is whole-section support; partial instruction splicing, startup replacement and arbitrary private compiler contexts are not implemented.

## First audited sections

| C unit | Pinned original input | Original section | C instruction bytes per release |
| --- | --- | ---: | ---: |
| `crtlower` | `tolower-3f4f60317b91.obj` | 1 | 14 |
| `crtupper` | `toupper-7d957d7e7888.obj` | 1 | 14 |
| `crtrand` | `rand-882885d22982.obj` | 1 | 58 |
| `crttell` | `tell-37eb63b7bf19.obj` | 1 | 17 |
| `crtrewnd` | `rewind-f3c5a99de0ef.obj` | 1 | 23 |
| `crterr` | `strerror-5d949b082315.obj` | 1 | 23 |
| `crtstd` | `iobaddr-1e7afff888d4.obj` | 1 | 31 |

These seven sections contain 180 instruction bytes per release and nine complete routines, including the private random-seed address helper. Complete native and generated CODE was inspected: every byte in these first ranges is an instruction; there are no embedded tables or alignment gaps. The range for each is `[0, section_size]`. The error messages and error-pointer table remain original DATA/CONST sections and receive no C credit. Aliased lowercase/uppercase public entries retain their original placed addresses.

Each candidate passed complete byte and LE probes for both target bindings. The production path uses the new C payload, rather than merely recompiling it for a comparison; regression tests explicitly distinguish C from original bytes and reject a mutated C payload through the complete build hash gate. All 27 tests and both complete executables pass.

## Registration

A target placement has this shape (schema example, not EPB values):

```json
{
  "omf": {"sha256": "<pinned 64-character SHA-256>", "section": 1},
  "address": 65536,
  "section": 1,
  "bindings": {"external_symbol_": [3, 1234]},
  "instruction_ranges": [[0, 14]]
}
```

`omf.section` selects the original object section. The outer `section` selects the compiled C section. The original hash, section and address must identify exactly one placement in that release's pinned OMF manifest. Original and replacement must be CODE; size must match completely. Duplicate placements, invalid identities and ambiguous selections fail. Symbols and LE object-relative targets are derived independently from the original object and manifest; do not copy Fate addresses.

Run `python tools/restore.py context <C-unit> --details`, `probe <C-unit>` and the normal `validate` gate. Tooling changes require `validate --full`. Probes compare all linked bytes and full relocation tuples to the hash-checked original section. The original oracle remains required even when C is registered.

## Attribution and provenance

Instruction ranges are explicit reviewed metadata, not an inference from the historical CODE class. They must be ordered, nonoverlapping, nonempty and within the whole section. Gaps are classified as data/padding. If the C source or a transitive header contains authored inline instructions, all audited instruction bytes remain assembly risk; this feature does not introduce inline-range exceptions. Remaining historical CODE and startup objects stay opaque. `c_from_omf` is included in `c` and must not be added a second time.

The first C idioms were compared with local Fate-RE `src/runtime/ascii_lowercase.c` and `src/runtime/random.c`, observed at checkout `c40590afc82baee7423c626e885e90a222ac2fbd`, then independently qualified against EPB objects. The other C routines follow their complete pinned EPB instruction/data contracts. Scratch source/flag-hash variants, compiler objects/logs/provenance and both releases' bound payloads remain under ignored `work/omf-crt/`. The original EPB compiler version remains unproven for other modules.
