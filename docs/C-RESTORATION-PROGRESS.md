# C restoration progress

Observed 2026-12-01T10:58:51+00:00. Seven CRT routines in six C units replace 43 instruction bytes in each release, with no handwritten inline instructions: signed magnitude, signed minimum, two scratch getters, block-header decoding, PSP getter and runtime return.

| Release | Remaining source assembly | Source-owned C | Assembly / source-owned instructions | Known assembly / code plus opaque | Opaque historical CODE |
| --- | ---: | ---: | ---: | ---: | ---: |
| Retail 1.0 | 319,316 bytes | 43 bytes | 99.986536% | 49.302116% | 50.691245% |
| Update | 308,409 bytes | 43 bytes | 99.986059% | 48.431518% | 51.561730% |

Inline assembly is included conservatively: a C section with inline instructions is charged entirely as assembly risk until audited ranges exist. This batch has none. Historical CODE/startup objects remain opaque; their names and provenance are not restored-C credit. Embedded tables/data and explicit padding directives are excluded from instruction totals. The DOS stub is outside the LE instruction audit.

Reproduce attribution with `python tools/restoration_coverage.py`. Counts use active NASM listing instruction bytes, including annotated `db` instruction encodings. Bindings select source **and address**, so repeated source variants cannot collide. Both production executables have passed their pinned whole-file size/SHA-256 gate, including relocation serialization.

The [timestamped history](C-RESTORATION-HISTORY.json) records the first EPB baseline and completed-batch observation: 475 seconds for 86 restored bytes across both builds. The naive projection for all remaining known assembly plus opaque CODE is approximately **82 days of continuous active work**. This is a very uncertain first-batch extrapolation, not an interpolated or credible completion date. There are no earlier measured EPB samples; subsequent batches will support a rolling estimate. Hardware/interrupt instructions may remain irreducible.
