# Current restoration state

The restoration goal is active. Current production acceptance:85 tests and both pinned executable sizes/hashes/LE records passed.

| Measure | Retail | Update |
| --- | ---: | ---: |
| Restored C instruction bytes | 11,614 | 11,611 |
| Authored inline assembly bytes | 280 | 282 |
| Standalone assembly bytes | 317,176 | 306,299 |
| Opaque historical CODE bytes | 318,346 | 318,346 |
| Assembly including inline /source-owned instructions | 96.470660% | 96.350945% |
| All unconverted instructions including opaque | 98.206099% | 98.175914% |

123 registered units; 119/120 active placements; 210/211 compiled CODE definitions. Historical sections:87/88. Mixed placements:20/21. Total restored C:23,225 bytes across releases. Registry and attribution are authoritative in [restoration-units.json](../tools/data/restoration-units.json); regenerate counts with `tools/restoration_coverage.py` against a fresh verified build.

Latest conversion: complete158-byte near-realloc module, all compiler-generated C per release. Current contracts and examples are indexed in [OMF notes](OMF-C-RESTORATION.md).

## Resume points

- [Failed attempts](C-RESTORATION-ATTEMPTS.md): read before another compiler group. Mathutil has two exact simpler functions but a mismatching complete section; DOS vector lookup still adds command-register transfers.
- [Shared engine](BUILD-SOURCE-REFERENCES.md): 148 source rewrites, exact research compile, **zero registered credit**. Main gates are native worklist overflow representation, remaining arithmetic/memory/caller/initialization review and complete authored-site accounting.

[Timing history](C-RESTORATION-HISTORY.json) retains timestamps and C totals for future estimates. Use three completed intervals, including zero-credit research; if gain is zero, expand backward through the last positive conversion. Subtract recorded pauses only. The last estimate was 119.4 continuous active days, highly uncertain; recompute after completed restoration or research intervals rather than treating it as a deadline.
