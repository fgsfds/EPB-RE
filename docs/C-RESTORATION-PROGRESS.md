# Current restoration state

The restoration goal is active. Current production acceptance:85 tests and both pinned executable sizes/hashes/LE records passed.

| Measure | Retail | Update |
| --- | ---: | ---: |
| Restored C instruction bytes | 11,456 | 11,453 |
| Authored inline assembly bytes | 280 | 282 |
| Standalone assembly bytes | 317,176 | 306,299 |
| Opaque historical CODE bytes | 318,504 | 318,504 |
| Assembly including inline /source-owned instructions | 96.517002% | 96.398813% |
| All unconverted instructions including opaque | 98.230504% | 98.200736% |

122 registered units; 118/119 active placements; 209/210 CODE definitions including aliases. Historical sections:86/87. Mixed placements:20/21. Total restored C:22,909 bytes across releases. Registry and attribution are authoritative in [restoration-units.json](../tools/data/restoration-units.json); regenerate counts with `tools/restoration_coverage.py` against a fresh verified build.

Latest conversion: complete38-byte debugger-entry module,19 C +13 authored instruction bytes and6 marker-data bytes per release. Current contracts and examples are indexed in [OMF notes](OMF-C-RESTORATION.md).

## Resume points

- [Failed attempts](C-RESTORATION-ATTEMPTS.md): read before another compiler group. Mathutil has two exact simpler functions but a mismatching complete section; DOS vector lookup still adds command-register transfers.
- [Shared engine](BUILD-SOURCE-REFERENCES.md): 148 source rewrites, exact research compile, **zero registered credit**. Main gates are native worklist overflow representation, remaining arithmetic/memory/caller/initialization review and complete authored-site accounting.

[Timing history](C-RESTORATION-HISTORY.json) retains timestamps and C totals for future estimates. Use three completed intervals, including zero-credit research; if gain is zero, expand backward through the last positive conversion. Subtract recorded pauses only. The last estimate was 690.1 continuous active days, highly uncertain; recompute after completed restoration or research intervals rather than treating it as a deadline.
