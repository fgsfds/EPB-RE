# Current restoration state

The restoration goal is active. Current production acceptance:87 tests and both pinned executable sizes/hashes/LE records passed.

| Measure | Retail | Update |
| --- | ---: | ---: |
| Restored C instruction bytes | 11,687 | 11,684 |
| Authored inline assembly bytes | 314 | 316 |
| Standalone assembly bytes | 317,069 | 306,192 |
| Opaque historical CODE bytes | 318,346 | 318,346 |
| Assembly including inline /source-owned instructions | 96.448476% | 96.328003% |
| All unconverted instructions including opaque | 98.194824% | 98.164446% |

125 registered units; 121/122 active placements; 212/213 compiled CODE definitions. Historical sections:87/88. Mixed placements:22/23. Total restored C:23,371 bytes across releases. Registry and attribution are authoritative in [restoration-units.json](../tools/data/restoration-units.json); regenerate counts with `tools/restoration_coverage.py` against a fresh verified build.

Latest conversion: complete2-byte interrupt-enable section,1 C return byte +1 authored STI per release. Current contracts and examples are indexed in [OMF notes](OMF-C-RESTORATION.md).

## Resume points

- [Failed attempts](C-RESTORATION-ATTEMPTS.md): read before another compiler group. The environment initializer still lacks native selector scheduling and completed bounds proofs; malloc/write baselines also remain unqualified.
- [Shared engine](BUILD-SOURCE-REFERENCES.md): 148 source rewrites, exact research compile, **zero registered credit**. Main gates are native worklist overflow representation, remaining arithmetic/memory/caller/initialization review and complete authored-site accounting.

[Timing history](C-RESTORATION-HISTORY.json) retains timestamps and C totals for future estimates. Use three completed intervals, including zero-credit research; if gain is zero, expand backward through the last positive conversion. Subtract recorded pauses only. The last estimate was 225.5 continuous active days, highly uncertain; recompute after completed restoration or research intervals rather than treating it as a deadline.
