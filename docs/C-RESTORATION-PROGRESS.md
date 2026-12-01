# C restoration progress

Observed 2026-12-01T15:18:17+00:00. Sixty-two compiler units restore 84 complete routine bodies in each image. This batch restores the complete string/file formatted-input adapters and their callbacks: 281 C instruction bytes per release, for totals of 3,903 retail and 3,873 update. None contain handwritten inline instructions.

| Release | Remaining source assembly | Restored C | Assembly / source-owned instructions | Known assembly / code plus opaque | Opaque historical CODE |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 317,214 bytes | 3,903 bytes | 98.784555% | 48.977569% | 50.419811% |
| update | 306,337 bytes | 3,873 bytes | 98.751491% | 48.106138% | 51.285659% |

This batch converts previously opaque CODE to verified source C; standalone assembly counts are unchanged. The source-owned denominator grows by 281 instruction bytes per release and opaque CODE falls by 281. Historical C totals 1,758 per release (`c_from_omf`), a subset of `c` that must not be added again. [The historical-section audit](OMF-C-RESTORATION.md) records complete identities, instruction ranges and contracts.

Inline assembly is included conservatively: C sections with authored instructions in source or transitive headers are charged entirely as assembly risk until audited inline ranges exist. Register-only ABI declarations and compiler intrinsic requests contain no authored instructions. Unregistered historical CODE/startup remains opaque and receives no C credit. Embedded data/table directives and omitted OMF range gaps are excluded. The DOS stub is outside the LE audit. Unqualified output-format adapter, strcpy/case-fold comparisons, stream allocator/pushback/string-output and previous diagnostic/fixed-writer/parser/scan/sound/drawing candidates remain scratch-only.

Both complete production sections pass code and relocation probes in both releases (117 and 164 bytes, four LE callback sites per image in total). Every byte in these ranges is an instruction. Scan-context writes and initialized callback-register lifetimes are verified against the native engine and callers. Both complete executables were rebuilt and pass pinned sizes and SHA-256 values, including LE serialization. Source-only exact acceptance was used; unchanged tooling most recently passed all 27 regression tests during shared-engine qualification. Reproduce attribution with `python tools/restoration_coverage.py` after passing validation. Compiler sessions were serialized, windowless and terminated. Game smoke tests were skipped.

[Shared-source research](BUILD-SOURCE-REFERENCES.md) proves that Redneck's historical engine C freshly compiles with pinned Watcom 10.5 to identical raw sections, publics, externals and OMF fixups, and identical bound bytes and LE sites in both releases. Historical source still contains assembly pragmas and needs a defined-arithmetic audit before production registration. It receives no restoration credit yet.

The [timestamped history](C-RESTORATION-HISTORY.json) records accepted completions and validation snapshots. This interval adds 562 C bytes across both releases in 699 seconds, including research, verification and publication overhead. The rolling three-interval slope is 1562 bytes in 1867 seconds. Linear extrapolation gives approximately **17.7 days of continuous work** for remaining known assembly plus opaque CODE, compared with the previous 26.3-day estimate. The latest interval alone projects 18.4 days. These are uncertain throughput projections, not promised dates; shared-source conversions and compiler blockers can change the slope sharply, and hardware/ABI instructions may be irreducible.

The preceding publication passed [GitHub build verification](https://github.com/fgsfds/EPB-RE/actions/runs/46675205271) for `2b96bfcc3f3102ef0e98e965ad9a70f134715d57`. Each new push requires observation of its own exact SHA.
