# Current restoration state

The restoration goal is active. Current production acceptance:88 tests and both pinned executable sizes/hashes/LE records passed.

| Measure | Retail | Update |
| --- | ---: | ---: |
| Restored C instruction bytes | 13,187 | 13,184 |
| Authored inline assembly bytes | 410 | 412 |
| Standalone assembly bytes | 317,069 | 306,192 |
| Opaque historical CODE bytes | 316,719 | 316,719 |
| Assembly including inline /source-owned instructions | 96.011988% | 95.877269% |
| All unconverted instructions including opaque | 97.963036% | 97.928695% |

128 registered units; 124/125 active placements; 229/230 compiled CODE definitions. Historical sections:90/91. Mixed placements:24/25. Total restored C:26,371 bytes across releases. Registry and attribution are authoritative in [restoration-units.json](../tools/data/restoration-units.json); regenerate counts with `tools/restoration_coverage.py` against a fresh verified build.

Latest conversion: complete735-byte double-vector module,713 C instruction bytes and22 alignment bytes per release, with no authored assembly. Current contracts and examples are indexed in [OMF notes](OMF-C-RESTORATION.md).

## Resume points

- [Failed attempts](C-RESTORATION-ATTEMPTS.md): read before another compiler group. The Init/fini dispatcher still differs in save order and priority lifetimes; retained timer-entry handoffs need real post-entry dependencies before reduction.
- [Shared engine](BUILD-SOURCE-REFERENCES.md): 148 source rewrites, exact research compile, **zero registered credit**. Main gates are native worklist overflow representation, remaining arithmetic/memory/caller/initialization review and complete authored-site accounting.

[Timing history](C-RESTORATION-HISTORY.json) retains timestamps and C totals for future estimates. Use three completed intervals, including zero-credit research; if gain is zero, expand backward through the last positive conversion. Subtract recorded pauses only. The last estimate was 23.5 continuous active days, highly uncertain; recompute after completed restoration or research intervals rather than treating it as a deadline.
