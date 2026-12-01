# C restoration progress

Observed 2026-12-01T13:08:59+00:00. Thirty-two compiler units restore 39 complete routine bodies in each image. This batch adds the 137-byte game frame-rate display to both releases. Restored totals are 2,124 retail and 2,094 update. None contain handwritten inline instructions.

| Release | Remaining source assembly | Restored C | Assembly / source-owned instructions | Known assembly / code plus opaque | Opaque historical CODE |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 317,235 bytes | 2,124 bytes | 99.334918% | 48.980811% | 50.691245% |
| update | 306,358 bytes | 2,094 bytes | 99.321126% | 48.109436% | 51.561730% |

Inline assembly is included conservatively: C sections with inline instructions in source or transitive headers are charged entirely as assembly risk until audited ranges exist. Numeric-byte pragmas are detected. Register-only ABI declarations emit no handwritten instructions. Historical CODE/startup objects remain opaque and receive no restored-C credit. Embedded data/table directives are excluded from instruction totals; the DOS stub is outside the LE audit. The frame-rate display's seven following alignment bytes remain assembly. Unqualified fixed-writer/parser/scan/player-sound/drawing candidates remain scratch-only and receive no credit.

Reproduce attribution with `python tools/restoration_coverage.py` after current passing validation. The complete 137-byte unit passed code and relocation probes in both releases, including ten LE data sites and both direct calls. Both production executables passed pinned whole-file sizes and SHA-256 values, including LE serialization. The sample in EDX, text pointer in EAX, shade in ECX and color in EBX have audited initialized lifetimes; register-only helpers encode the original evaluation order without authored opcodes. The renderer adapter uses promoted 32-bit argument words with actual values 31 and -21. Source-only exact acceptance was used; unchanged tooling previously passed 13 regression tests. DOSBox Staging ran compiler sessions windowlessly and exited; game smoke tests were skipped.

The [timestamped history](C-RESTORATION-HISTORY.json) records observed completions and validation-input snapshot hashes. The latest interval added 274 C bytes across both releases in 749 seconds. The rolling estimate uses three completed intervals: 834 bytes in 2085 seconds. Linear extrapolation gives approximately **37 days of continuous work** for remaining known assembly plus opaque CODE, compared with the preceding 56-day estimate. The latest interval alone projects 40.5 days. Larger routines and compiler blockers can change throughput sharply, and some hardware/ABI instructions may be irreducible. This is a highly uncertain projection, not a promised completion date.

The preceding publication passed [GitHub build verification](https://github.com/fgsfds/EPB-RE/actions/runs/46651281254) for `eef18b8efa45e13d7b3daaf91e540a1269e81526`. Each new push requires observation of its own exact SHA.
