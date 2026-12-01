# C restoration progress

Observed 2026-12-01T12:56:30+00:00. Thirty-one compiler units restore 38 complete routine bodies in each image. This batch adds a control-word setter (6 bytes) and exponent formatting (163 bytes): 169 new C instruction bytes per release. Restored totals are 1,987 retail and 1,957 update. None contain handwritten inline instructions.

| Release | Remaining source assembly | Restored C | Assembly / source-owned instructions | Known assembly / code plus opaque | Opaque historical CODE |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 317,372 bytes | 1,987 bytes | 99.377816% | 49.001964% | 50.691245% |
| update | 306,495 bytes | 1,957 bytes | 99.365541% | 48.130950% | 51.561730% |

Inline assembly is included conservatively: C sections with inline instructions in source or transitive headers are charged entirely as assembly risk until audited ranges exist. Numeric-byte pragmas are detected. Register-only ABI declarations emit no handwritten instructions. Historical CODE/startup objects remain opaque and receive no restored-C credit. Embedded data/table directives are excluded from instruction totals; the DOS stub is outside the LE audit. Unqualified fixed-writer/parser/scan/player-sound/drawing candidates remain scratch-only and receive no credit.

Reproduce attribution with `python tools/restoration_coverage.py` after current passing validation. The complete 169-byte unit passed code and relocation probes in both releases, including the setter's one LE data site. Both production executables passed pinned whole-file sizes and SHA-256 values, including LE serialization. The retained assembly preserves the exponent entry at +6 and the shared POP ESI/RET at +167; its fixed writer remains assembly. Incoming width in EBX is initialized by the actual call site and remains unwritten until its C capture. Source-only exact acceptance was used; unchanged tooling previously passed 13 regression tests. DOSBox Staging ran compiler sessions windowlessly and exited; game smoke tests were skipped.

The [timestamped history](C-RESTORATION-HISTORY.json) records observed completions and validation-input snapshot hashes. The latest interval added 338 C bytes across both releases in 708 seconds. The rolling estimate uses three completed intervals: 658 bytes in 2487 seconds. Linear extrapolation gives approximately **56 days of continuous work** for remaining known assembly plus opaque CODE, compared with the preceding 25.1-day estimate. The earlier large classifier batch has left the three-interval window; current small-helper and unsuccessful compiler work lower the measured rate. The latest interval alone projects 31 days. Larger routines and compiler blockers can change throughput sharply, and some hardware/ABI instructions may be irreducible. This is a highly uncertain projection, not a promised completion date.

The preceding publication passed [GitHub build verification](https://github.com/fgsfds/EPB-RE/actions/runs/46649277808) for `5e965384dfe49a0ca0e54c414dae754efef2713b`. Each new push requires observation of its own exact SHA.
