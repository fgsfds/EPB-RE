# C restoration progress

Observed 2026-12-01T11:18:28+00:00. Thirteen C units restore fifteen routines. The latest batch adds callback registration (27 bytes), two CRT initialization entries (52 bytes), and both map-tile classifiers (70 + 78 bytes) in each release. Restored instruction bytes total 368 retail and 426 update; all are free of handwritten inline instructions.

| Release | Remaining source assembly | Restored C | Assembly / source-owned instructions | Known assembly / code plus opaque | Opaque historical CODE |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 318,991 bytes | 368 bytes | 99.884769% | 49.251936% | 50.691245% |
| update | 308,026 bytes | 426 bytes | 99.861891% | 48.371373% | 51.561730% |

Inline assembly is included conservatively: C sections with inline instructions in their source or transitive headers are charged entirely as assembly risk until independently audited ranges exist. Numeric-byte pragmas are also detected. None of the integrated C units emit handwritten instructions. Historical CODE/startup objects remain opaque and receive no restored-C credit. Embedded data/table directives are excluded from instruction totals. The DOS stub is outside the LE instruction audit. Alignment instructions remain assembly: the update sprite trigger retains six bytes, and each map-classifier pair retains 12 bytes.

Reproduce attribution with `python tools/restoration_coverage.py` after current passing validation. Both production executables passed the pinned whole-file size/SHA-256 gate, including all LE records. Each new C unit also passed exact per-target byte and relocation probes: 10 LE sites per release in the callback units and none in the classifiers. This batch changes sources, registrations and placement manifests, so the source-only exact gate was used. The prior tooling regression gate passed 13 tests.

The [timestamped history](C-RESTORATION-HISTORY.json) records completed-batch observations and input-snapshot hashes. The latest interval restored 454 bytes across both releases in 645 seconds. Linear extrapolation from that measured interval gives approximately **21 days of continuous work** for remaining known assembly plus opaque CODE; the preceding projection was 31 days. This remains highly uncertain: compiler blockers and large routines can change throughput sharply, and some hardware/ABI instructions may be irreducible. It is not a promised completion date.

The preceding publication passed [GitHub build verification](https://github.com/fgsfds/EPB-RE/actions/runs/46633589413) for `7861ce21d44217b39420c6472fe7be103c6744c7`. Each new push requires observation of its own exact SHA.
