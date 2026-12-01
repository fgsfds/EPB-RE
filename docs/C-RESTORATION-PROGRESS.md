# C restoration progress

Observed 2026-12-01T11:24:19+00:00. Fourteen compiler units restore 15 routine identities in both images, with separate retail/update sprite-trigger variants. This turn restored callback registration, two CRT startup entries, both map classifiers, and the retail sprite trigger. Restored instruction bytes total 452 retail and 426 update; all are free of handwritten inline instructions.

| Release | Remaining source assembly | Restored C | Assembly / source-owned instructions | Known assembly / code plus opaque | Opaque historical CODE |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 318,907 bytes | 452 bytes | 99.858466% | 49.238967% | 50.691245% |
| update | 308,026 bytes | 426 bytes | 99.861891% | 48.371373% | 51.561730% |

Inline assembly is included conservatively: C sections with inline instructions in their source or transitive headers are charged entirely as assembly risk until independently audited ranges exist. Numeric-byte pragmas are also detected. None of the integrated C units emit handwritten instructions. Historical CODE/startup objects remain opaque and receive no restored-C credit. Embedded data/table directives are excluded from instruction totals. The DOS stub is outside the LE instruction audit. Alignment remains assembly: sprite triggers retain 12 bytes in retail and six in the update; each map-classifier pair retains 12 bytes.

Reproduce attribution with `python tools/restoration_coverage.py` after current passing validation. Both production executables passed their pinned whole-file size/SHA-256 gate, including LE records. The retail sprite probe checks all 84 bytes and its relocated data-string operand; the shared update source also passed its 58-byte probe. Callback and classifier units passed both-version byte/LE probes. Source-only exact acceptance was used; the unchanged tooling previously passed 13 regression tests.

The [timestamped history](C-RESTORATION-HISTORY.json) records completed observations and input-snapshot hashes. The latest interval added 84 C bytes in 351 seconds. To reduce single-routine noise, the rolling estimate now uses the latest three completed intervals: 792 bytes in 1528 seconds. Linear extrapolation gives approximately **29 days of continuous work** for remaining known assembly plus opaque CODE. The preceding single-interval projection was 21 days. Compiler blockers and larger routines can change throughput sharply, and hardware/ABI instructions may be irreducible; this is a highly uncertain projection, not a promised completion date.

The preceding publication passed [GitHub build verification](https://github.com/fgsfds/EPB-RE/actions/runs/46635243898) for `28ab282cdb05431c649ba8587368971cd9318a77`. Each new push requires observation of its own exact SHA.
