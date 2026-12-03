# Current restoration state

The restoration goal is active. Current production acceptance:87 tests and both pinned executable sizes/hashes/LE records passed.

| Measure | Retail | Update |
| --- | ---: | ---: |
| Restored C instruction bytes | 12,231 | 12,228 |
| Authored inline assembly bytes | 406 | 408 |
| Standalone assembly bytes | 317,069 | 306,192 |
| Opaque historical CODE bytes | 317,704 | 317,704 |
| Assembly including inline /source-owned instructions | 96.290331% | 96.164703% |
| All unconverted instructions including opaque | 98.110780% | 98.078965% |

126 registered units; 122/123 active placements; 217/218 compiled CODE definitions. Historical sections:88/89. Mixed placements:23/24. Total restored C:24,459 bytes across releases. Registry and attribution are authoritative in [restoration-units.json](../tools/data/restoration-units.json); regenerate counts with `tools/restoration_coverage.py` against a fresh verified build.

Latest conversion: complete642-byte GUS timer module,544 C +92 authored instruction bytes and6 alignment bytes per release. Current contracts and examples are indexed in [OMF notes](OMF-C-RESTORATION.md).

## Resume points

- [Failed attempts](C-RESTORATION-ATTEMPTS.md): read before another compiler group. The Init/fini dispatcher still differs in save order and priority lifetimes; retained timer-entry handoffs need real post-entry dependencies before reduction.
- [Shared engine](BUILD-SOURCE-REFERENCES.md): 148 source rewrites, exact research compile, **zero registered credit**. Main gates are native worklist overflow representation, remaining arithmetic/memory/caller/initialization review and complete authored-site accounting.

[Timing history](C-RESTORATION-HISTORY.json) retains timestamps and C totals for future estimates. Use three completed intervals, including zero-credit research; if gain is zero, expand backward through the last positive conversion. Subtract recorded pauses only. The last estimate was 35.0 continuous active days, highly uncertain; recompute after completed restoration or research intervals rather than treating it as a deadline.
