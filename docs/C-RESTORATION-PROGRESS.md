# Current restoration state

The restoration goal is active. Current production acceptance:88 tests and both pinned executable sizes/hashes/LE records passed.

| Measure | Retail | Update |
| --- | ---: | ---: |
| Restored C instruction bytes | 12,474 | 12,471 |
| Authored inline assembly bytes | 410 | 412 |
| Standalone assembly bytes | 317,069 | 306,192 |
| Opaque historical CODE bytes | 317,454 | 317,454 |
| Assembly including inline /source-owned instructions | 96.219462% | 96.091515% |
| All unconverted instructions including opaque | 98.073237% | 98.040781% |

127 registered units; 123/124 active placements; 219/220 compiled CODE definitions. Historical sections:89/90. Mixed placements:24/25. Total restored C:24,945 bytes across releases. Registry and attribution are authoritative in [restoration-units.json](../tools/data/restoration-units.json); regenerate counts with `tools/restoration_coverage.py` against a fresh verified build.

Latest conversion: complete250-byte GUS/MIDI interrupt-service module,243 C +4 authored instruction bytes and3 alignment bytes per release. Current contracts and examples are indexed in [OMF notes](OMF-C-RESTORATION.md).

## Resume points

- [Failed attempts](C-RESTORATION-ATTEMPTS.md): read before another compiler group. The Init/fini dispatcher still differs in save order and priority lifetimes; retained timer-entry handoffs need real post-entry dependencies before reduction.
- [Shared engine](BUILD-SOURCE-REFERENCES.md): 148 source rewrites, exact research compile, **zero registered credit**. Main gates are native worklist overflow representation, remaining arithmetic/memory/caller/initialization review and complete authored-site accounting.

[Timing history](C-RESTORATION-HISTORY.json) retains timestamps and C totals for future estimates. Use three completed intervals, including zero-credit research; if gain is zero, expand backward through the last positive conversion. Subtract recorded pauses only. The last estimate was 34.0 continuous active days, highly uncertain; recompute after completed restoration or research intervals rather than treating it as a deadline.
