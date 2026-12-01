# C restoration progress

Observed 2026-12-01T13:34:39+00:00. Thirty-three compiler units restore 41 complete routine bodies in each image. This batch adds the 5-byte clock thunk and 16-byte NULL-stream flush dispatcher: 21 new C instruction bytes per release. Restored totals are 2,145 retail and 2,115 update. None contain handwritten inline instructions.

| Release | Remaining source assembly | Restored C | Assembly / source-owned instructions | Known assembly / code plus opaque | Opaque historical CODE |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 317,214 bytes | 2,145 bytes | 99.328342% | 48.977569% | 50.691245% |
| update | 306,337 bytes | 2,115 bytes | 99.314318% | 48.106138% | 51.561730% |

Inline assembly is included conservatively: C sections with inline instructions in source or transitive headers are charged entirely as assembly risk until audited ranges exist. Numeric-byte pragmas are detected. Register-only ABI declarations emit no handwritten instructions. Historical CODE/startup objects remain opaque and receive no restored-C credit. Embedded data/table directives are excluded from instruction totals; the DOS stub is outside the LE audit. The clock/flush group's preceding zero remains data. Unqualified diagnostic/fixed-writer/parser/scan/player-sound/drawing candidates remain scratch-only and receive no credit. In particular, none of the diagnostic routine's 713 bytes or its rejected inline experiment enter production.

Reproduce attribution with `python tools/restoration_coverage.py` after current passing validation. The complete 21-byte unit passed code and relocation probes in both releases, including all three relative CRT targets and zero LE sites. Pinned OMF public symbols identify `__clock_`, `__flush_` and `flushall_`; the clock callee preserves EBX/ECX/EDX. Both production executables passed pinned whole-file sizes and SHA-256 values, including LE serialization. Source-only exact acceptance was used; unchanged tooling previously passed 13 regression tests. DOSBox Staging ran compiler sessions windowlessly and exited; game smoke tests were skipped.

The [timestamped history](C-RESTORATION-HISTORY.json) records observed completions and validation-input snapshot hashes. The latest interval added 42 C bytes across both releases in 1540 seconds, including the unsuccessful larger diagnostic investigation. The rolling estimate uses three completed intervals: 654 bytes in 2997 seconds. Linear extrapolation gives approximately **67.9 days of continuous work** for remaining known assembly plus opaque CODE, compared with the preceding 37-day estimate. The latest interval alone projects 543.3 days and shows why small batches with compiler blockers are poor stand-alone forecasts. Larger routines and compiler blockers can change throughput sharply, and some hardware/ABI instructions may be irreducible. This is a highly uncertain projection, not a promised completion date.

The preceding publication passed [GitHub build verification](https://github.com/fgsfds/EPB-RE/actions/runs/46653453932) for `65c060a79011d1fc2fcdbd33ab3bf544be52bfaa`. Each new push requires observation of its own exact SHA.
