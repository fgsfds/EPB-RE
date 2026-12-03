# Current restoration state

The restoration goal is active. Current production acceptance:87 tests and both pinned executable sizes/hashes/LE records passed.

| Measure | Retail | Update |
| --- | ---: | ---: |
| Restored C instruction bytes | 11,686 | 11,683 |
| Authored inline assembly bytes | 313 | 315 |
| Standalone assembly bytes | 317,071 | 306,194 |
| Opaque historical CODE bytes | 318,346 | 318,346 |
| Assembly including inline /source-owned instructions | 96.448780% | 96.328317% |
| All unconverted instructions including opaque | 98.194978% | 98.164603% |

124 registered units; 120/121 active placements; 211/212 compiled CODE definitions. Historical sections:87/88. Mixed placements:21/22. Total restored C:23,369 bytes across releases. Registry and attribution are authoritative in [restoration-units.json](../tools/data/restoration-units.json); regenerate counts with `tools/restoration_coverage.py` against a fresh verified build.

Latest conversion: complete105-byte common-init runtime section,72 C +33 authored bytes per release. Runtime mixed audits now retain source/declaration/CODE pins and NASM instruction/data totals. Current contracts and examples are indexed in [OMF notes](OMF-C-RESTORATION.md).

## Resume points

- [Failed attempts](C-RESTORATION-ATTEMPTS.md): read before another compiler group. Near-malloc segment preservation and text-write parameter homes remain unqualified; see their saved baselines and open correctness checks.
- [Shared engine](BUILD-SOURCE-REFERENCES.md): 148 source rewrites, exact research compile, **zero registered credit**. Main gates are native worklist overflow representation, remaining arithmetic/memory/caller/initialization review and complete authored-site accounting.

[Timing history](C-RESTORATION-HISTORY.json) retains timestamps and C totals for future estimates. Use three completed intervals, including zero-credit research; if gain is zero, expand backward through the last positive conversion. Subtract recorded pauses only. The last estimate was 79.0 continuous active days, highly uncertain; recompute after completed restoration or research intervals rather than treating it as a deadline.
