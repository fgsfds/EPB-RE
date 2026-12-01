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
| `rterrno` | `seterrno-62c116b234df.obj` | 1 | 52 |
| `rtflall` | `flushall-4e9980965f46.obj` | 1 | 52 |
| `rtvprint` | `vprintf-b404698a136b.obj` | 1 | 17 |
| `rtprint` | `printf-bcdf9d665ee7.obj` | 1 | 34 |
| `rtputs` | `puts-9273bff13f9f.obj` | 1 | 45 |
| `rtflen` | `filelen-9abab34067e0.obj` | 1 | 61 |
| `rttty` | `chktty-a32e400a31bd.obj` | 1 | 49 |
| `rtflush` | `flush-e775f4475762.obj` | 1 | 217 |

These fifteen sections contain 707 instruction bytes per release and 22 complete routines, including the private random-seed address helper and the shared error/flush entry groups. Complete native and generated CODE was inspected: every byte in these audited ranges is an instruction; there are no embedded tables or alignment gaps. The range for each is `[0, section_size]`. The error messages and error-pointer table remain original DATA/CONST sections and receive no C credit. Aliased lowercase/uppercase public entries retain their original placed addresses.

Each candidate passed complete byte and LE probes for both target bindings. The production path uses the new C payload, rather than merely recompiling it for a comparison; regression tests explicitly distinguish C from original bytes and reject a mutated C payload through the complete build hash gate. The tooling passed all 27 regression tests at its full acceptance gate; subsequent source-only batches pass all complete-section probes and both whole-executable gates.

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

## Additional I/O section contracts

The second batch adds eight sections and 527 instruction bytes per release, all compiled with `/4r /s /or /bt=dos`. The error setters share their body; flushall counts matching stream records and flushes pending output. The vprintf/printf adapters preserve the original Watcom stack argument cursor. Puts returns the second character-call result on failure and uses defined wrapping for count-plus-one. Filelength restores the previous descriptor position even when the end-position seek fails, then returns the saved end result. Terminal flags use initialized BL/CL byte identities.

The 217-byte per-stream flush body retries partial writes. Its cursor is an unsigned 32-bit address, so updating it by a failed-write result does not form an invalid C pointer before the loop exits. Remaining-byte and negative-seek arithmetic also wrap explicitly. The input buffer is initialized in EBX, tested for NULL, then read unchanged into EDI only on the successful branch. Reset loads the buffer into EAX before clearing the buffered count. Plain C first emitted 215 bytes, then an early EDI handoff emitted a differently ordered 217; the final complete body and all relocations match both releases. No authored inline instructions are needed.

`crtstrm.h` is explicitly a 20-byte prefix view; it is not the original 26-byte record stride. Its prefix and 8-byte link widths are compile-time checked. These routines dereference links and fields but do not step by sizeof(Stream). The standard-stream selector retains its separate 26-byte record view.

EPB's flush loop differs from the earlier Fate flush implementation, so it was reconstructed from the pinned EPB section. Fate's `errno.c` and stream-layout header were consulted as idiom references; the complete EPB objects and bindings remain the qualification authority. Full source/object/log/provenance/header variants are archived under ignored `work/omf-io/`.
