# Current restoration state

The restoration goal is active. Current production acceptance:88 tests and both pinned executable sizes/hashes/LE records passed.

| Measure | Retail | Update |
| --- | ---: | ---: |
| Restored C instruction bytes | 14,869 | 14,866 |
| Authored inline assembly bytes | 655 | 657 |
| Standalone assembly bytes | 317,069 | 306,192 |
| Opaque historical CODE bytes | 314,761 | 314,761 |
| Assembly including inline /source-owned instructions | 95.529371% | 95.379140% |
| All unconverted instructions including opaque | 97.703111% | 97.664327% |

133 registered units; 129/130 active placements; 252/253 compiled CODE definitions. Historical sections:95/96. Mixed placements:28/29. Total restored C:29,735 bytes across releases. Registry and attribution are authoritative in [restoration-units.json](../tools/data/restoration-units.json); regenerate counts with `tools/restoration_coverage.py` against a fresh verified build.

Latest conversion: complete527-byte MACT fixed-math module,343 C instruction bytes and180 authored helper bytes per release. Current contracts and examples are indexed in [OMF notes](OMF-C-RESTORATION.md).

## Resume points

- [Failed attempts](C-RESTORATION-ATTEMPTS.md): read before another compiler group. The Init/fini dispatcher still differs in save order and priority lifetimes; retained timer-entry handoffs need real post-entry dependencies before reduction.
- [Shared engine](BUILD-SOURCE-REFERENCES.md): 148 source rewrites, exact research compile, **zero registered credit**. Main gates are native worklist overflow representation, remaining arithmetic/memory/caller/initialization review and complete authored-site accounting.

[Timing history](C-RESTORATION-HISTORY.json) retains timestamps and C totals for future estimates. Use three completed intervals, including zero-credit research; if gain is zero, expand backward through the last positive conversion. Subtract recorded pauses only. The last estimate was 27.9 continuous active days, highly uncertain; recompute after completed restoration or research intervals rather than treating it as a deadline.
