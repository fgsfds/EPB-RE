# Current restoration state

The restoration goal is active. Current production acceptance:88 tests and both pinned executable sizes/hashes/LE records passed.

| Measure | Retail | Update |
| --- | ---: | ---: |
| Restored C instruction bytes | 13,449 | 13,446 |
| Authored inline assembly bytes | 427 | 429 |
| Standalone assembly bytes | 317,069 | 306,192 |
| Opaque historical CODE bytes | 316,439 | 316,439 |
| Assembly including inline /source-owned instructions | 95.936183% | 95.799005% |
| All unconverted instructions including opaque | 97.922562% | 97.887530% |

130 registered units; 126/127 active placements; 232/233 compiled CODE definitions. Historical sections:92/93. Mixed placements:25/26. Total restored C:26,895 bytes across releases. Registry and attribution are authoritative in [restoration-units.json](../tools/data/restoration-units.json); regenerate counts with `tools/restoration_coverage.py` against a fresh verified build.

Latest conversion: complete195-byte AudioLib command-line module,194 C instruction bytes and one alignment byte per release, with no authored assembly. Current contracts and examples are indexed in [OMF notes](OMF-C-RESTORATION.md).

## Resume points

- [Failed attempts](C-RESTORATION-ATTEMPTS.md): read before another compiler group. The Init/fini dispatcher still differs in save order and priority lifetimes; retained timer-entry handoffs need real post-entry dependencies before reduction.
- [Shared engine](BUILD-SOURCE-REFERENCES.md): 148 source rewrites, exact research compile, **zero registered credit**. Main gates are native worklist overflow representation, remaining arithmetic/memory/caller/initialization review and complete authored-site accounting.

[Timing history](C-RESTORATION-HISTORY.json) retains timestamps and C totals for future estimates. Use three completed intervals, including zero-credit research; if gain is zero, expand backward through the last positive conversion. Subtract recorded pauses only. The last estimate was 58.7 continuous active days, highly uncertain; recompute after completed restoration or research intervals rather than treating it as a deadline.
