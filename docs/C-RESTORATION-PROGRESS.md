# Current restoration state

The restoration goal is active. Current production acceptance:88 tests and both pinned executable sizes/hashes/LE records passed.

| Measure | Retail | Update |
| --- | ---: | ---: |
| Restored C instruction bytes | 14,526 | 14,523 |
| Authored inline assembly bytes | 475 | 477 |
| Standalone assembly bytes | 317,069 | 306,192 |
| Opaque historical CODE bytes | 315,288 | 315,288 |
| Assembly including inline /source-owned instructions | 95.625621% | 95.478405% |
| All unconverted instructions including opaque | 97.756110% | 97.718232% |

132 registered units; 128/129 active placements; 248/249 compiled CODE definitions. Historical sections:94/95. Mixed placements:27/28. Total restored C:29,049 bytes across releases. Registry and attribution are authoritative in [restoration-units.json](../tools/data/restoration-units.json); regenerate counts with `tools/restoration_coverage.py` against a fresh verified build.

Latest conversion: complete961-byte MACT utility module,904 C instruction bytes and31 authored division/callback bytes per release. Current contracts and examples are indexed in [OMF notes](OMF-C-RESTORATION.md).

## Resume points

- [Failed attempts](C-RESTORATION-ATTEMPTS.md): read before another compiler group. The Init/fini dispatcher still differs in save order and priority lifetimes; retained timer-entry handoffs need real post-entry dependencies before reduction.
- [Shared engine](BUILD-SOURCE-REFERENCES.md): 148 source rewrites, exact research compile, **zero registered credit**. Main gates are native worklist overflow representation, remaining arithmetic/memory/caller/initialization review and complete authored-site accounting.

[Timing history](C-RESTORATION-HISTORY.json) retains timestamps and C totals for future estimates. Use three completed intervals, including zero-credit research; if gain is zero, expand backward through the last positive conversion. Subtract recorded pauses only. The last estimate was 24.0 continuous active days, highly uncertain; recompute after completed restoration or research intervals rather than treating it as a deadline.
