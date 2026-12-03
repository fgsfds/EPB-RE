# Current restoration state

The restoration goal is active. Current production acceptance:88 tests and both pinned executable sizes/hashes/LE records passed.

| Measure | Retail | Update |
| --- | ---: | ---: |
| Restored C instruction bytes | 15,289 | 15,286 |
| Authored inline assembly bytes | 683 | 685 |
| Standalone assembly bytes | 317,069 | 306,192 |
| Opaque historical CODE bytes | 314,313 | 314,313 |
| Assembly including inline /source-owned instructions | 95.409274% | 95.255197% |
| All unconverted instructions including opaque | 97.638232% | 97.598338% |

134 registered units; 130/131 active placements; 253/254 compiled CODE definitions. Historical sections:96/97. Mixed placements:29/30. Total restored C:30,575 bytes across releases. Registry and attribution are authoritative in [restoration-units.json](../tools/data/restoration-units.json); regenerate counts with `tools/restoration_coverage.py` against a fresh verified build.

Latest conversion: complete448-byte buffered-write module,420 C instruction bytes and28 authored bytes per release. Current contracts and examples are indexed in [OMF notes](OMF-C-RESTORATION.md).

## Resume points

- [Failed attempts](C-RESTORATION-ATTEMPTS.md): read before another compiler group. The Init/fini dispatcher still differs in save order and priority lifetimes; retained timer-entry handoffs need real post-entry dependencies before reduction.
- [Shared engine](BUILD-SOURCE-REFERENCES.md): 148 source rewrites, exact research compile, **zero registered credit**. Main gates are native worklist overflow representation, remaining arithmetic/memory/caller/initialization review and complete authored-site accounting.

[Timing history](C-RESTORATION-HISTORY.json) retains timestamps and C totals for future estimates. Use three completed intervals, including zero-credit research; if gain is zero, expand backward through the last positive conversion. Subtract recorded pauses only. The last estimate was 64.4 continuous active days, highly uncertain; recompute after completed restoration or research intervals rather than treating it as a deadline.
