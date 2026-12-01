# C restoration progress

Observed 2026-12-01T12:44:42+00:00. Thirty compiler units restore 36 complete routine bodies in each image. This batch adds fraction trimming (95 bytes) and exchange of the heap-allocation control word (16 bytes): 111 new C instruction bytes per release. Restored totals are 1,818 retail and 1,788 update. None contain handwritten inline instructions.

| Release | Remaining source assembly | Restored C | Assembly / source-owned instructions | Known assembly / code plus opaque | Opaque historical CODE |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 317,541 bytes | 1,818 bytes | 99.430735% | 49.028057% | 50.691245% |
| update | 306,664 bytes | 1,788 bytes | 99.420331% | 48.157489% | 51.561730% |

Inline assembly is included conservatively: C sections with inline instructions in source or transitive headers are charged entirely as assembly risk until audited ranges exist. Numeric-byte pragmas are detected. Register-only ABI declarations emit no handwritten instructions. Historical CODE/startup objects remain opaque and receive no restored-C credit. Embedded data/table directives are excluded from instruction totals; the DOS stub is outside the LE audit. Unqualified parser/scan/player-sound/drawing candidates remain scratch-only and receive no credit.

Reproduce attribution with `python tools/restoration_coverage.py` after current passing validation. Both new units passed complete code and relocation probes in both releases: 95 bytes/zero LE sites and 16 bytes/two LE data sites. Both production executables passed pinned whole-file sizes and SHA-256 values, including LE serialization. The retained assembly caller still targets the same trim entry point. The exchanged heap word is modeled as unsigned after inspecting its allocator consumers. Source-only exact acceptance was used; unchanged tooling previously passed 13 regression tests. DOSBox Staging ran compiler sessions windowlessly and exited; game smoke tests were skipped.

The [timestamped history](C-RESTORATION-HISTORY.json) records observed completions and validation-input snapshot hashes. The latest interval added 222 C bytes across both releases in 628 seconds, including unsuccessful parser research. The rolling estimate uses three completed intervals: 2156 bytes in 3653 seconds. Linear extrapolation gives approximately **25.1 days of continuous work** for remaining known assembly plus opaque CODE, compared with the preceding 24.8-day estimate. The latest interval alone projects 41.9 days. Larger routines and compiler blockers can change throughput sharply, and some hardware/ABI instructions may be irreducible. This is a highly uncertain projection, not a promised completion date.

The preceding publication passed [GitHub build verification](https://github.com/fgsfds/EPB-RE/actions/runs/46647562779) for `47cec93cd0ecf6df8dc4a09207222271c9a492e2`. Each new push requires observation of its own exact SHA.
