# C restoration progress

Observed 2026-12-01T11:43:49+00:00. Twenty-one compiler units restore 25 complete routine bodies in each image, with release-specific variants where needed. This batch adds both string-format sections, four sound-owner lookup variants, and exit-handler registration. Restored instruction bytes total 740 retail and 710 update; all are free of handwritten inline instructions.

| Release | Remaining source assembly | Restored C | Assembly / source-owned instructions | Known assembly / code plus opaque | Opaque historical CODE |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 318,619 bytes | 740 bytes | 99.768286% | 49.194500% | 50.691245% |
| update | 307,742 bytes | 710 bytes | 99.769818% | 48.326774% | 51.561730% |

Inline assembly is included conservatively: C sections with inline instructions in source or transitive headers are charged entirely as assembly risk until audited ranges exist. Numeric-byte pragmas are detected. None of the integrated C units emit handwritten instructions. Historical CODE/startup objects remain opaque and receive no restored-C credit. Embedded data/table directives are excluded from instruction totals; the DOS stub is outside the LE audit. All sound-lookup alignment (12 bytes per routine in retail, 14 in update) remains assembly. The 397-byte sound-scan candidate is unregistered scratch, not coverage.

Reproduce attribution with `python tools/restoration_coverage.py` after current passing validation. The new format sections passed complete 74-byte and 50-byte probes in both releases; lookups passed 52/50-byte probes with three LE sites each; exit registration passed 60-byte/five-LE-site probes. Both production executables passed their pinned whole-file sizes and SHA-256 values, including LE serialization. Source-only exact acceptance was used; the unchanged tooling previously passed 13 regression tests.

The [timestamped history](C-RESTORATION-HISTORY.json) records observed completions and input-snapshot hashes. The latest interval added 572 C bytes across both releases in 1170 seconds. The rolling estimate uses three completed intervals: 1110 bytes in 2166 seconds. Linear extrapolation gives approximately **29 days of continuous work** for remaining known assembly plus opaque CODE, compared with the preceding 29-day estimate. Compiler blockers and large routines can change throughput sharply, and hardware/ABI instructions may be irreducible. This is a highly uncertain projection, not a promised completion date.

The preceding publication passed [GitHub build verification](https://github.com/fgsfds/EPB-RE/actions/runs/46636244061) for `aa4b5bd5b4014c0e5e9b5213cfee0d81f46b7787`. Each new push requires observation of its own exact SHA.
