# Current restoration state

The restoration goal is active. Current production acceptance:88 tests and both pinned executable sizes/hashes/LE records passed.

| Measure | Retail | Update |
| --- | ---: | ---: |
| Restored C instruction bytes | 13,255 | 13,252 |
| Authored inline assembly bytes | 427 | 429 |
| Standalone assembly bytes | 317,069 | 306,192 |
| Opaque historical CODE bytes | 316,634 | 316,634 |
| Assembly including inline /source-owned instructions | 95.992454% | 95.857106% |
| All unconverted instructions including opaque | 97.952532% | 97.918012% |

129 registered units; 125/126 active placements; 230/231 compiled CODE definitions. Historical sections:91/92. Mixed placements:25/26. Total restored C:26,507 bytes across releases. Registry and attribution are authoritative in [restoration-units.json](../tools/data/restoration-units.json); regenerate counts with `tools/restoration_coverage.py` against a fresh verified build.

Latest conversion: complete85-byte Pentium FDIV diagnostic,68 C instruction bytes and17 authored x87 bytes per release. Current contracts and examples are indexed in [OMF notes](OMF-C-RESTORATION.md).

## Resume points

- [Failed attempts](C-RESTORATION-ATTEMPTS.md): read before another compiler group. The Init/fini dispatcher still differs in save order and priority lifetimes; retained timer-entry handoffs need real post-entry dependencies before reduction.
- [Shared engine](BUILD-SOURCE-REFERENCES.md): 148 source rewrites, exact research compile, **zero registered credit**. Main gates are native worklist overflow representation, remaining arithmetic/memory/caller/initialization review and complete authored-site accounting.

[Timing history](C-RESTORATION-HISTORY.json) retains timestamps and C totals for future estimates. Use three completed intervals, including zero-credit research; if gain is zero, expand backward through the last positive conversion. Subtract recorded pauses only. The last estimate was 256.2 continuous active days, highly uncertain; recompute after completed restoration or research intervals rather than treating it as a deadline.
