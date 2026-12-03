# Current restoration state

The restoration goal is active. Current production acceptance:88 tests and both pinned executable sizes/hashes/LE records passed.

| Measure | Retail | Update |
| --- | ---: | ---: |
| Restored C instruction bytes | 16,298 | 16,295 |
| Authored inline assembly bytes | 722 | 724 |
| Standalone assembly bytes | 317,069 | 306,192 |
| Opaque historical CODE bytes | 313,241 | 313,241 |
| Assembly including inline /source-owned instructions | 95.121659% | 94.958402% |
| All unconverted instructions including opaque | 97.482273% | 97.439713% |

135 registered units; 131/132 active placements; 271/272 compiled CODE definitions. Historical sections:97/98. Mixed placements:31/32. Total restored C:32,593 bytes across releases. Registry and attribution are authoritative in [restoration-units.json](../tools/data/restoration-units.json); regenerate counts with `tools/restoration_coverage.py` against a fresh verified build.

Latest conversion: complete616-byte keyboard utility,581 C instruction bytes,19 authored bytes and16 padding bytes per release. The71-byte comparator is retained native pending its address contract; net C gain510 bytes per release. Current contracts and examples are indexed in [OMF notes](OMF-C-RESTORATION.md).

## Resume points

- [Failed attempts](C-RESTORATION-ATTEMPTS.md): read before another compiler group. The Init/fini dispatcher still differs in save order and priority lifetimes; retained timer-entry handoffs need real post-entry dependencies before reduction.
- [Shared engine](BUILD-SOURCE-REFERENCES.md): 148 source rewrites, exact research compile, **zero registered credit**. Main gates are native worklist overflow representation, remaining arithmetic/memory/caller/initialization review and complete authored-site accounting.

[Timing history](C-RESTORATION-HISTORY.json) retains timestamps and C totals for future estimates. Use three completed intervals, including zero-credit research; if gain is zero, expand backward through the last positive conversion. Subtract recorded pauses only. The last estimate was 21.3 continuous active days, highly uncertain; recompute after completed restoration or research intervals rather than treating it as a deadline.
