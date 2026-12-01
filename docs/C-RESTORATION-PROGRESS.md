# C restoration progress

Observed 2026-12-01T11:07:43+00:00. Nine C units restore ten routines: seven CRT leaves, checked descriptor closing, stream-position calculation, and the update sprite-trigger check. Restored instruction bytes total 141 in retail and 199 in the update. There are no handwritten inline instructions in these units.

| Release | Remaining source assembly | Restored C | Assembly / source-owned instructions | Known assembly / code plus opaque | Opaque historical CODE |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 319,218 bytes | 141 bytes | 99.955849% | 49.286985% | 50.691245% |
| update | 308,253 bytes | 199 bytes | 99.935484% | 48.407020% | 51.561730% |

Inline assembly is included conservatively: C sections with inline instructions in their source or transitive headers are charged entirely as assembly risk until independently audited ranges exist. Numeric-byte pragmas are also detected. This batch has none. Historical CODE/startup objects remain opaque and receive no restored-C credit. Embedded tables/data and explicit data/padding directives are excluded from instruction totals. The DOS stub is outside the LE instruction audit. The six update sprite-trigger alignment bytes remain assembly and receive no C credit.

Reproduce attribution with `python tools/restoration_coverage.py` after a current passing validation. The audit checks source/output provenance through `doctor`, counts active NASM listing instruction bytes (including annotated `db` encodings), and checks section sizes. Both production executables passed pinned whole-file size/SHA-256 verification, including relocation serialization; 13 tooling tests passed. All three new units also passed their per-target byte/LE probes.

The [timestamped history](C-RESTORATION-HISTORY.json) records real completed-batch observations. The latest interval restored 254 bytes across both releases in 532 seconds, including investigation, integration and verification time. Linear extrapolation from that interval gives approximately **31 days of continuous active work** for remaining known assembly plus opaque CODE, versus the first-batch projection of 82 days. This remains highly uncertain: two small batches do not predict large-routine throughput, and hardware/ABI instructions may be irreducible. The projection is not a promised completion date.

The first publication and vendor-notice correction passed [GitHub build verification](https://github.com/fgsfds/EPB-RE/actions/runs/46632297553) for `4db60f58aa50c4e9c5207d77918f572b8c7b281b`. New pushes require their own exact-SHA observation.
