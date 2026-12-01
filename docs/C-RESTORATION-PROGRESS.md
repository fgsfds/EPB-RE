# C restoration progress

Observed 2026-12-01T12:34:14+00:00. Twenty-eight compiler units restore 34 complete routine bodies in each image. This batch adds four byte/word port wrappers (38 bytes), interrupt disable (2 bytes) and the stack-availability query (9 bytes) to each release: 49 new C instruction bytes per image. Restored totals are 1,707 retail and 1,677 update. None contain handwritten inline instructions.

| Release | Remaining source assembly | Restored C | Assembly / source-owned instructions | Known assembly / code plus opaque | Opaque historical CODE |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 317,652 bytes | 1,707 bytes | 99.465492% | 49.045196% | 50.691245% |
| update | 306,775 bytes | 1,677 bytes | 99.456317% | 48.174920% | 51.561730% |

Inline assembly is included conservatively: C sections with inline instructions in source or transitive headers are charged entirely as assembly risk until audited ranges exist. Numeric-byte pragmas are detected. Register-only ABI declarations emit no handwritten instructions. Historical CODE/startup objects remain opaque and receive no restored-C credit. Embedded data/table directives are excluded from instruction totals; the DOS stub is outside the LE audit. The final port-wrapper zero remains separate data. Unqualified scan/player-sound/drawing candidates remain scratch-only and receive no credit. Reconfirming an already registered routine adds no restoration credit.

Reproduce attribution with `python tools/restoration_coverage.py` after current passing validation. All four new units passed complete code and relocation probes in both releases: 18 bytes/zero LE sites, 20 bytes/zero sites, 2 bytes/zero sites and 9 bytes/one site. Both production executables passed pinned whole-file sizes and SHA-256 values, including LE serialization. Source-only exact acceptance was used; unchanged tooling previously passed 13 regression tests. DOSBox Staging ran compiler sessions windowlessly and exited; game smoke tests were skipped.

The [timestamped history](C-RESTORATION-HISTORY.json) records observed completions and validation-input snapshot hashes. The latest interval added 98 C bytes across both releases in 1151 seconds, including unsuccessful compiler research. The rolling estimate uses three completed intervals: 2506 bytes in 4195 seconds. Linear extrapolation gives approximately **24.8 days of continuous work** for remaining known assembly plus opaque CODE, compared with the preceding 20.2-day estimate. The latest interval alone projects 174.1 days. Larger routines and compiler blockers can change throughput sharply, and some hardware/ABI instructions may be irreducible. This is a highly uncertain projection, not a promised completion date.

The preceding publication passed [GitHub build verification](https://github.com/fgsfds/EPB-RE/actions/runs/46644438037) for `afeff78a91c2c9f66a51636094759a917058752f`. Each new push requires observation of its own exact SHA.
