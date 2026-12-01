# C restoration progress

Observed 2026-12-01T15:06:38+00:00. Sixty compiler units restore 76 complete routine bodies in each image. This batch restores division, environment lookup, strlen, strcat and memcpy: 266 C instruction bytes per release, for totals of 3,622 retail and 3,592 update. None contain handwritten inline instructions.

| Release | Remaining source assembly | Restored C | Assembly / source-owned instructions | Known assembly / code plus opaque | Opaque historical CODE |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 317,214 bytes | 3,622 bytes | 98.871074% | 48.977569% | 50.463197% |
| update | 306,337 bytes | 3,592 bytes | 98.841025% | 48.106138% | 51.329786% |

This batch converts previously opaque CODE to verified source C; standalone assembly counts are unchanged. The source-owned denominator grows by 266 instruction bytes per release and opaque CODE falls by 266. Historical C totals 1,477 per release (`c_from_omf`), a subset of `c` that must not be added again. [The historical-section audit](OMF-C-RESTORATION.md) records complete identities, instruction ranges and contracts.

Inline assembly is included conservatively: C sections with authored instructions in source or transitive headers are charged entirely as assembly risk until audited inline ranges exist. Register-only ABI declarations and compiler intrinsic requests contain no authored instructions. Unregistered historical CODE/startup remains opaque and receives no C credit. Embedded data/table directives and omitted OMF range gaps are excluded. The DOS stub is outside the LE audit. Unqualified strcpy/case-fold comparisons, stream allocator/pushback/string-output and previous diagnostic/fixed-writer/parser/scan/sound/drawing candidates remain scratch-only.

All five complete production sections pass code and relocation probes in both releases (56, 97, 25, 51 and 37 bytes, one LE site per image). Every byte in these ranges is an instruction. Compiler small-model/segment-save options reproduce the original ES handling; the C string/memory intrinsics use standard preconditions and the division source records its valid C arithmetic domain. Both complete executables were rebuilt and pass pinned sizes and SHA-256 values, including LE serialization. Source-only exact acceptance was used; unchanged tooling most recently passed all 27 regression tests during shared-engine qualification. Reproduce attribution with `python tools/restoration_coverage.py` after passing validation. Compiler sessions were serialized, windowless and terminated. Game smoke tests were skipped.

[Shared-source research](BUILD-SOURCE-REFERENCES.md) proves that Redneck's historical engine C freshly compiles with pinned Watcom 10.5 to identical raw sections, publics, externals and OMF fixups, and identical bound bytes and LE sites in both releases. Historical source still contains assembly pragmas and needs a defined-arithmetic audit before production registration. It receives no restoration credit yet.

The [timestamped history](C-RESTORATION-HISTORY.json) records accepted completions and validation snapshots. This interval adds 532 C bytes across both releases in 572 seconds, including research, verification and publication overhead. The rolling three-interval slope is 1540 bytes in 2741 seconds. Linear extrapolation gives approximately **26.3 days of continuous work** for remaining known assembly plus opaque CODE, compared with the previous 26.9-day estimate. The latest interval alone projects 15.9 days. These are uncertain throughput projections, not promised dates; shared-source conversions and compiler blockers can change the slope sharply, and hardware/ABI instructions may be irreducible.

The preceding publication passed [GitHub build verification](https://github.com/fgsfds/EPB-RE/actions/runs/46673387370) for `3826d21e9de243ca9738f68c5c6b4507054afc83`. Each new push requires observation of its own exact SHA.
