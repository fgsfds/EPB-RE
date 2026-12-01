# C restoration progress

Observed 2026-12-01T14:47:10+00:00. Fifty compiler units restore 66 complete routine bodies in each image. This batch restores the complete fputc section and descriptor-mode query/setter: 270 C instruction bytes per release, for totals of 3,122 retail and 3,092 update. None contain handwritten inline instructions.

| Release | Remaining source assembly | Restored C | Assembly / source-owned instructions | Known assembly / code plus opaque | Opaque historical CODE |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 317,214 bytes | 3,122 bytes | 99.025398% | 48.977569% | 50.540397% |
| update | 306,337 bytes | 3,092 bytes | 99.000740% | 48.106138% | 51.408305% |

This batch converts previously opaque CODE to verified source C; standalone assembly byte counts are unchanged. The source-owned denominator grows by 270 instruction bytes per release and opaque CODE falls by 270. Historical C totals 977 per release (`c_from_omf`), a subset of `c` that must not be added again. [The historical-section audit](OMF-C-RESTORATION.md) records complete identities, instruction ranges and contracts.

Inline assembly is included conservatively: C sections with authored instructions in source or transitive headers are charged entirely as assembly risk until audited inline ranges exist. Register-only ABI declarations emit no authored instructions. Unregistered historical CODE/startup remains opaque and receives no C credit. Embedded data/table directives and omitted OMF range gaps are excluded. The DOS stub is outside the LE audit. Unqualified allocator/pushback/string-output and previous diagnostic/fixed-writer/parser/scan/sound/drawing candidates remain scratch-only.

Both new complete sections pass code and relocation probes in both releases (164 and 106 bytes, five LE sites per release). Both complete production executables were rebuilt and pass pinned sizes and SHA-256 values, including LE serialization. Source-only exact acceptance was used; unchanged tooling most recently passed all 27 regression tests in the shared-engine qualification turn. Reproduce attribution with `python tools/restoration_coverage.py` after current passing validation. Compiler sessions were serialized, windowless and terminated. Game smoke tests were skipped.

[Shared-source research](BUILD-SOURCE-REFERENCES.md) now proves that Redneck's historical engine C freshly compiles with pinned Watcom 10.5 to identical raw sections, publics, externals and OMF fixups, and identical bound bytes and LE sites in both releases. Historical source still contains assembly pragmas and needs a defined-arithmetic audit before production registration. It receives no restoration credit yet.

The [timestamped history](C-RESTORATION-HISTORY.json) records accepted completions and validation snapshots. This interval adds 540 C bytes across both releases in 1573 seconds, including the intervening shared-engine qualification, research and publication. The rolling three-interval slope is 1954 bytes in 4351 seconds. Linear extrapolation gives approximately **32.9 days of continuous work** for remaining known assembly plus opaque CODE, compared with the previous 43.9-day estimate. The latest interval alone projects 43.1 days. These are uncertain throughput projections, not promised dates; large shared-source conversions and compiler blockers can change the slope sharply, and hardware/ABI instructions may be irreducible.

The preceding publication passed [GitHub build verification](https://github.com/fgsfds/EPB-RE/actions/runs/46669350474) for `cbb2f58c5a9519eaf2c330cec42375d9f91e90bb`. Each new push requires observation of its own exact SHA.
