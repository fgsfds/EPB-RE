# C restoration progress

Observed 2026-12-01T15:32:05+00:00. Sixty-four compiler units restore 88 complete routine bodies in each image. This batch restores far-memory copy and the full I/O exit/close-all section: 145 C instruction bytes per release, for totals of 4,048 retail and 4,018 update. None contain handwritten inline instructions.

| Release | Remaining source assembly | Restored C | Assembly / source-owned instructions | Known assembly / code plus opaque | Opaque historical CODE |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 317,214 bytes | 4,048 bytes | 98.739969% | 48.977569% | 50.397423% |
| update | 306,337 bytes | 4,018 bytes | 98.705354% | 48.106138% | 51.262889% |

This batch converts previously opaque CODE to verified source C; standalone assembly counts are unchanged. The source-owned denominator grows by 145 instruction bytes per release and opaque CODE falls by 145. Historical C totals 1,903 per release (`c_from_omf`), a subset of `c` that must not be added again. [The historical-section audit](OMF-C-RESTORATION.md) records complete identities, instruction ranges and contracts.

Inline assembly is included conservatively: C sections with authored instructions in source or transitive headers are charged entirely as assembly risk until audited inline ranges exist. Register-only ABI declarations and compiler intrinsic requests contain no authored instructions. Unregistered historical CODE/startup remains opaque and receives no C credit. Embedded data/table directives and omitted OMF range gaps are excluded. The DOS stub is outside the LE audit. Unqualified stream initializer/tokenizer/output-format adapter, strcpy/case-fold comparisons, stream allocator/pushback/string-output and previous diagnostic/fixed-writer/parser/scan/sound/drawing candidates remain scratch-only.

Both complete production sections pass code and relocation probes in both releases (40 and 105 bytes, three LE sites per image in total). Every byte in these ranges is an instruction. Compiler-generated far-pointer segment handling and initialized cleanup stride/list lifetimes match the native code. The initializer's matched scratch bytes receive no C credit because its allocation-failure return path needs a defined-semantics audit. The periodic full validation passes all 27 tooling tests and both complete executable sizes/SHA-256 values, including LE serialization. Reproduce attribution with `python tools/restoration_coverage.py` after passing validation. Compiler sessions were serialized, windowless and terminated. Game smoke tests were skipped.

[Shared-source research](BUILD-SOURCE-REFERENCES.md) proves that Redneck's historical engine C freshly compiles with pinned Watcom 10.5 to identical raw sections, publics, externals and OMF fixups, and identical bound bytes and LE sites in both releases. Historical source still contains assembly pragmas and needs a defined-arithmetic audit before production registration. It receives no restoration credit yet.

The [timestamped history](C-RESTORATION-HISTORY.json) records accepted completions and validation snapshots. This interval adds 290 C bytes across both releases in 828 seconds, including research, verification and publication overhead. The rolling three-interval slope is 1384 bytes in 2099 seconds. Linear extrapolation gives approximately **22.4 days of continuous work** for remaining known assembly plus opaque CODE, compared with the previous 17.7-day estimate. The latest interval alone projects 42.2 days. These are uncertain throughput projections, not promised dates; shared-source conversions and compiler/semantic blockers can change the slope sharply, and hardware/ABI instructions may be irreducible.

The preceding publication passed [GitHub build verification](https://github.com/fgsfds/EPB-RE/actions/runs/46677570808) for `6ebb3443dd92a87e5298ec7ab30a381d7a07f829`. Each new push requires observation of its own exact SHA.
