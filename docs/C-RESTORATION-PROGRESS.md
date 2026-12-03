# Current restoration state

The restoration goal is paused. Last production checkpoint: `63efa776a499992affea07bb8a9c13dfa5bae6f7` ([CI passed](https://github.com/fgsfds/EPB-RE/actions/runs/46996870429)); 85 tests and both pinned executable sizes/hashes/LE records passed. Documentation cleanup adds no C credit or new production acceptance.

| Measure | Retail | Update |
| --- | ---: | ---: |
| Restored C instruction bytes | 11,437 | 11,434 |
| Authored inline assembly bytes | 267 | 269 |
| Standalone assembly bytes | 317,176 | 306,299 |
| Opaque historical CODE bytes | 318,542 | 318,542 |
| Assembly including inline /source-owned instructions | 96.522440% | 96.404425% |
| All unconverted instructions including opaque | 98.233455% | 98.203738% |

121 registered units; 117/118 active placements; 208/209 CODE definitions including aliases. Historical sections:85/86. Mixed placements:19/20. Total restored C:22,871 bytes across releases. Registry and attribution are authoritative in [restoration-units.json](../tools/data/restoration-units.json); regenerate counts with `tools/restoration_coverage.py` against a fresh verified build.

Latest conversion: complete46-byte DOS close/commit/open module,13 C +33 authored bytes per release. Before that, abort/terminate added24 pure C bytes per release. Current contracts and examples are indexed in [OMF notes](OMF-C-RESTORATION.md).

## Resume points

- [Failed attempts](C-RESTORATION-ATTEMPTS.md): read before another compiler group. The final short-BX routing and modf x87 trials did not qualify; production stayed unchanged.
- [Shared engine](BUILD-SOURCE-REFERENCES.md): 148 source rewrites, exact research compile, **zero registered credit**. Main gates are native worklist overflow representation, remaining arithmetic/memory/caller/initialization review and complete authored-site accounting.
- Local pause/probe details: `work/paused-restoration-state.json`; scratch is ignored and not guaranteed on another checkout.

[Timing history](C-RESTORATION-HISTORY.json) retains timestamps and C totals for future estimates. Use three completed intervals, including zero-credit research; if gain is zero, expand backward through the last positive conversion. Subtract recorded pauses only. The last estimate was 452.7 continuous active days, highly uncertain; recompute after actual restoration progress rather than treating it as a deadline.
