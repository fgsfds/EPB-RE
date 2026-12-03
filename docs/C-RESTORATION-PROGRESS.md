# Current restoration state

The restoration goal is active. Current production acceptance:88 tests and both pinned executable sizes/hashes/LE records passed.

| Measure | Retail | Update |
| --- | ---: | ---: |
| Restored C instruction bytes | 13,622 | 13,619 |
| Authored inline assembly bytes | 444 | 446 |
| Standalone assembly bytes | 317,069 | 306,192 |
| Opaque historical CODE bytes | 316,249 | 316,249 |
| Assembly including inline /source-owned instructions | 95.886270% | 95.747478% |
| All unconverted instructions including opaque | 97.895839% | 97.860350% |

131 registered units; 127/128 active placements; 233/234 compiled CODE definitions. Historical sections:93/94. Mixed placements:26/27. Total restored C:27,241 bytes across releases. Registry and attribution are authoritative in [restoration-units.json](../tools/data/restoration-units.json); regenerate counts with `tools/restoration_coverage.py` against a fresh verified build.

Latest conversion: complete190-byte CRT substring search,173 C instruction bytes and17 authored comparison bytes per release. Current contracts and examples are indexed in [OMF notes](OMF-C-RESTORATION.md).

## Resume points

- [Failed attempts](C-RESTORATION-ATTEMPTS.md): read before another compiler group. The Init/fini dispatcher still differs in save order and priority lifetimes; retained timer-entry handoffs need real post-entry dependencies before reduction.
- [Shared engine](BUILD-SOURCE-REFERENCES.md): 148 source rewrites, exact research compile, **zero registered credit**. Main gates are native worklist overflow representation, remaining arithmetic/memory/caller/initialization review and complete authored-site accounting.

[Timing history](C-RESTORATION-HISTORY.json) retains timestamps and C totals for future estimates. Use three completed intervals, including zero-credit research; if gain is zero, expand backward through the last positive conversion. Subtract recorded pauses only. The last estimate was 50.9 continuous active days, highly uncertain; recompute after completed restoration or research intervals rather than treating it as a deadline.
