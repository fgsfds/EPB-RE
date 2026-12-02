# C restoration progress

## DOS interrupt wrapper production conversion (2026-12-02T20:42:18+00:00)

The complete 78-byte `intdos` module now comes from `src/runtime/rtintdos.c`: **33 C instruction bytes and 45 explicitly authored bytes per release**. C generates ABI preservation, carry publication, error-helper arguments/call and the final return reload. The retained raw register-transfer/interrupt boundary is fully counted as assembly. Raw CODE/publics/externals and its one relative OMF fixup match; both full placements qualify with zero LE sites. Full validation passes 75 tests, both fixed executable sizes/SHA-256 values and LE serialization; doctor confirms current identities.

The core balances its two temporary stack words and restores EBP. It loads all six native input words before any output store, preserving alias behavior, writes all six outputs, and captures actual carry as zero or UINT_MAX. The C publication retains that exact representation. Private EAX is consumed only after SBB and before argument setup overwrites it. The original error translator retains its side effects; its returned status is discarded, and C reloads the output EAX field. Actual clock callers initialize only AH for DOS2Ch: the retained foreign boundary loads native representations without introducing C reads of unspecified register fields. [The audit](OMF-C-RESTORATION.md) records the full contracts.

| Release | Assembly including inline (bytes) | C bytes | Assembly / source-owned instructions | Known assembly / all code | Opaque CODE / all code |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 317,408 | 11,323 | 96.555542% | 49.026446% | 49.224617% |
| update | 306,533 | 11,320 | 96.438605% | 48.155823% | 50.065824% |

Total C is **22,643 bytes** across both releases. Standalone assembly remains 317,176/306,299; authored inline is 232/234. Source-owned instructions are 328,731/317,853; opaque CODE falls to 318,691 per release. All still-unconverted instructions including opaque CODE are 98.251063% / 98.221647% of all code. There are 118 registered compiler units and **114/115 active placements**, directly counted from target registrations. Earlier headline counts overstated active placements by three per release; this correction changes no byte attribution. Compiled CODE has 202/203 entry definitions including aliases: 159/160 historical plus 43 native-source definitions. Historical sections are 82/83; audited mixed placements are 17/18. One hundred units contain no authored instructions.

Three date/time profiles emit 49/54/58 rather than 53 bytes, differing in register-save order and tail merging. They remain unregistered with zero C credit. The first intdos candidate matches 78 bytes except carry publication scheduling; consuming the initialized EAX result at the real native point closes the complete match without a false clobber or padding.

This interval adds 66 C bytes in 585 active seconds and exposes 90 authored bytes from 156 formerly opaque bytes. It includes previous publication/CI observation, stopped date/time trials, ABI/error-helper derivation, bounded intdos trials and full acceptance. The three-interval window adds 162 C bytes in 3544 seconds, anchored at 2026-12-02T19:43:14+00:00, excluding zero pause seconds. The whole-goal linear estimate is **319.4 continuous active days** remaining (previously 340.2); the latest interval projects 129.4 days. This estimate remains highly uncertain and includes opaque CODE and failed research. Weekly usage was 39% at the start, within the <1% / >95% thresholds. Compiler sessions were serialized, windowless and terminated; gameplay smoke was skipped.

## DOS drive production conversion (2026-12-02T20:32:33+00:00)

The complete 40-byte DOS drive module now comes from `src/runtime/rtdrive.c`: **20 C instruction bytes and 20 explicitly authored bytes per release**, retaining both void APIs. C generates pointer transfers, service-byte assignments, DWORD stores and register preservation. Six audited spans retain interrupt/AX operations, zero seeds, DEC and final AX/EAX clears. Raw CODE/publics/externals/fixups and both complete placements match, with zero LE sites. Full validation passes 75 tests and both original executable sizes/SHA-256 values; doctor confirms current inputs. [The audit](OMF-C-RESTORATION.md) records caller bounds and register contracts.

| Release | Assembly including inline (bytes) | C bytes | Assembly / source-owned instructions | Known assembly / all code | Opaque CODE / all code |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 317,363 | 11,290 | 96.564766% | 49.019496% | 49.236665% |
| update | 306,488 | 11,287 | 96.448116% | 48.148753% | 50.078078% |

Total C is **22,577 bytes** across both releases. Standalone assembly remains 317,176/306,299; authored inline is 187/189. Source-owned instructions are 328,653/317,775; opaque CODE is 318,769 per release. Including opaque code, all still-unconverted instructions are 98.256161% / 98.226831% of all code. There are 117 compiler units, 116/117 active placements and 199/200 routine entries. One hundred units contain no authored instructions; mixed placements are 16/17. Historical sections are 81/82 with 156/157 entries, plus 43 native-source entries per release.

This interval adds 40 C bytes in 1941 active seconds and exposes 40 authored bytes from 80 formerly opaque bytes. It includes preceding publication/CI observation, caller/header derivation, compiler trials, audit and verification. The three-interval window adds 204 C bytes in 4754 active seconds, anchored at 2026-12-02T19:13:19+00:00, excluding zero pause seconds. The linear whole-goal estimate is **340.2 continuous active days** remaining (previously 331.2); the latest interval projects 708.4 days. These estimates remain highly uncertain and include opaque CODE and failed research. Weekly usage is 38%, within the <1% / >95% thresholds. Compiler sessions were serialized, windowless and terminated; gameplay smoke was skipped.

## Segment-reader production conversion (2026-12-02T20:00:12+00:00)

The complete 40-byte `segread` section now comes from `src/runtime/rtsegr.c` in production: **28 C instruction bytes and 12 explicitly authored bytes per release**. The six original MOV EAX,Sreg reads stay assembly; C generates the six WORD stores and ABI preservation. Raw CODE/publics/externals/fixups and both full bound placements match. There are no relocation or LE sites. Full validation passes 75 tests, both original executable sizes/SHA-256 values and LE records; doctor confirms fresh inputs.

Direct selector-return declarations fail E1121; the assembler's 32-bit MOV spelling fails E1156, and its 16-bit spelling emits 46 rather than 40 bytes because of six extra prefixes. Literal assembler encodings instead retain each complete native read. Their twelve bytes are pinned and counted as assembly, never compiler-C or padding. No compiled object or executable is patched. Every return consumes only defined AX; no unknown GP high bits are captured. The shared 12-byte output type and all field extents match the actual production caller.

| Release | Assembly including inline | Restored C | Assembly / source-owned instructions | Known assembly / all code | Opaque CODE / all code |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 317,343 bytes | 11,270 bytes | 96.570434% | 49.016407% | 49.242843% |
| update | 306,468 bytes | 11,267 bytes | 96.453963% | 48.145611% | 50.084362% |

Total C is **22,537 bytes** across both releases. Standalone assembly remains 317,176/306,299; authored inline is 167/169. Source-owned instructions grow to 328,613/317,735; opaque CODE falls to 318,809 per release. Including opaque code, all still-unconverted instructions are 98.259250% / 98.229973% of all code. There are 116 compiler units, 115/116 active placements and 197/198 routine entries. One hundred units contain no authored instructions; mixed placements are 15/16. Historical sections are 80/81 with 154/155 entries, plus 43 native-source entries per release.

This interval adds 56 C bytes in 1018 active seconds and exposes 24 authored bytes from 80 formerly opaque bytes across both releases. It includes preceding publication/CI observation, compiler diagnostics, the encoding trial, manual ISA/ABI/site audit and full production acceptance. The three-interval window has a corrected net 154 C bytes in 3493 active seconds, anchored at 2026-12-02T19:01:59+00:00, excluding 0 pause seconds. This window now contains the -10-byte attribution correction, 108 wrapper bytes and 56 reader bytes; the earlier 284-byte clock interval has left the window. Its linear whole-goal estimate is **331.2 continuous active days** remaining (previously 142.1); the latest interval projects 265.4 days. These estimates remain highly uncertain and include failed research and opaque CODE. Weekly usage was 36% at the start, within the <1% / >95% thresholds. Compiler sessions were serialized, windowless and terminated; gameplay smoke was skipped.

## Interrupt-wrapper production conversion (2026-12-02T19:43:14+00:00)

The complete 29-byte `int386` and 25-byte `int386x` sections now come from C in the production build: **54 C instruction bytes per release, no authored instructions**. Every raw byte, public entry, external index and all three combined OMF fixups match; both bound placements qualify with zero LE sites. The actual segment reader and interrupt-dispatch core remain original opaque helpers and receive no C credit. Full validation passes 75 tests, both original executable sizes/SHA-256 values and LE records; doctor confirms fresh inputs.

The same 28-byte register union and 12-byte segment record are now included by the existing DPMI caller and both C implementations. All GP/segment helper effects and output initialization were inspected in native code. The compiler naturally keeps the extended wrapper's output pointer in EBP; no EBP input auxiliary, hidden getter or false clobber is used. The local segment block remains live through both calls. DPMI's complete 410-byte body, existing seven authored bytes and 33 LE sites remain exact after sharing the header and refreshing its audit source pins. Apogee/Dose notices and GPL terms remain intact.

| Release | Assembly including inline | Restored C | Assembly / source-owned instructions | Known assembly / all code | Opaque CODE / all code |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 317,331 bytes | 11,242 bytes | 96.578538% | 49.014553% | 49.249022% |
| update | 306,456 bytes | 11,239 bytes | 96.462330% | 48.143726% | 50.090646% |

Credited C rises to **22,481 bytes** across both releases. Standalone assembly remains 317,176/306,299; authored inline remains 155/157. Source-owned instructions are 328,573/317,695; opaque CODE falls to 318,849 per release. Including opaque code, all still-unconverted instructions are 98.263575% / 98.234372% of all code. There are 115 compiler units, 114/115 active placements and 196/197 routine entries. One hundred units contain no authored instructions; mixed placements remain 14/15. Historical sections are 79/80 with 153/154 entries, plus 43 native-source entries in each release.

The independent GUS patch group is stopped at 308/300/311 bytes versus 303. No matched prefix, slot/copy hypothesis or partial routine is registered. Its bound/packed-member review remains open. Compiler sessions were serialized, windowless and terminated; gameplay smoke was skipped.

This interval adds 108 C bytes in 1795 active seconds, including preceding publication/CI observation, stopped patch research, helper ABI derivation and full integration. The three-interval window has a corrected net 382 C bytes in 3717 active seconds, anchored at 2026-12-02T18:41:17+00:00, excluding 0 pause seconds. Its linear whole-goal estimate is **142.1 continuous active days** remaining (previously 85.3); the latest interval projects 242.7 days. Estimates remain highly uncertain and include failed research and opaque CODE. Weekly usage was 34% at the start, within the <1% / >95% thresholds. The preceding automatic push run for `efdf9c5` completed successfully; no manual dispatch is needed for that commit.

## Initializer semantic and attribution correction (2026-12-02T19:13:19+00:00)

The previous pure-C initializer acceptance incorrectly excluded a known returning-fatal NULL-store path. That qualification is withdrawn. The complete `rtifile` module now retains the two actual nullable stores as **five audited assembly bytes per release**, with **114 C bytes**. C passes pointer values to the foreign stores and never evaluates a link-member dereference after the returning failure handler. There is no false noreturn assertion, invented recovery, altered branch or narrower failure domain. The native fault/store continuation is preserved.

Both full 119-byte placements, all eleven OMF fixups and eight LE sites per release still match. Full validation passes 75 tests and both original executable sizes/SHA-256 values including LE serialization; doctor confirms fresh inputs. The stores at 88..90 and 100..101 have complete source/header/declaration/CODE/range pins. Native EBX/ECX/EAX producers, both allocation paths and the returning-fatal path are explicitly audited. Compiler sessions were serialized, windowless and terminated; game smoke was skipped.

| Release | Assembly including inline | Restored C | Assembly / source-owned instructions | Known assembly / all code | Opaque CODE / all code |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 317,331 bytes | 11,188 bytes | 96.594413% | 49.014553% | 49.257362% |
| update | 306,456 bytes | 11,185 bytes | 96.478729% | 48.143726% | 50.099129% |

Credited C is corrected from 22,383 to **22,373 bytes** across both releases; authored inline rises to 155/157 bytes. Standalone assembly remains 317,176/306,299. Source-owned instructions remain 328,519/317,641 and opaque CODE 318,903 per release. Including opaque code, all unconverted instructions are 98.271915% / 98.242855% of all code. There are 113 compiler units, 112/113 active placements and 194/195 routine entries. Pure units fall to 98; audited mixed placements are 14/15. The reported earlier values remain in history with explicit correction references.

This correction took 680 active seconds, including prior publication and CI observation. It claims **no new C conversion** and has no finite latest-interval C throughput. The three-interval window contains a corrected net 512 C bytes in 2991 active seconds, anchored at 2026-12-02T18:23:28+00:00, excluding 0 pause seconds. Its linear whole-goal estimate is **85.3 continuous active days** remaining (previously 173.1), with high uncertainty. The changed window and corrected credit are recorded explicitly; no negative-gain interval is presented as rewrite speed. Weekly usage was 33% at the start, within the <1% / >95% thresholds.

## Clock production conversion (2026-12-02T19:01:59+00:00)

The complete 142-byte CRT clock module now comes from `src/runtime/rtclock.c` in production: **142 C instruction bytes per release, no authored assembly**. Its three entries remain 0/91/102. Raw CODE, external ordering and all six OMF fixups match; both complete bound payloads and three LE sites per release qualify. Full validation passes 75 tests, both original executable sizes/SHA-256 values and LE serialization; doctor confirms current identities. Compiler sessions were exclusive, windowless and terminated; gameplay smoke was skipped.

There are 113 registered compiler units: 112 retail / 113 update placements and 194/195 routine entries. Ninety-nine units contain no authored instructions; mixed-unit counts remain 13/14. Historical sections are 77/78 with 151/152 entries, plus 43 native-source entries per image. Total credited C is **22,383 bytes** across both releases. The original four-byte clock-start BSS remains external and receives no instruction credit.

| Release | Assembly including inline | Restored C | Assembly / source-owned instructions | Known assembly / all code | Opaque CODE / all code |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 317,326 bytes | 11,193 bytes | 96.592891% | 49.013781% | 49.257362% |
| update | 306,451 bytes | 11,190 bytes | 96.477155% | 48.142941% | 50.099129% |

Standalone assembly remains 317,176/306,299 bytes and authored inline remains 150/152. Source-owned instructions grow to 328,519/317,641; opaque CODE falls to 318,903 per release. Including opaque code, all still-unconverted instructions are 98.271143% / 98.242070% of all code. Shared-engine and GUS-address candidates remain unregistered.

The native 28-byte DOS register block is retained. AH=2Ch is the only required service input; the original wrapper writes every output word before C consumes its CH/CL/DH/DL bytes. Unsigned arithmetic is bounded even for byte255: 15,555 minutes, 933,555 seconds and 93,355,755 centiseconds. Every private EAX/EDX read follows a complete assignment or full zero plus an initialized byte. The elapsed routine keeps both clock-start reads and the native single-midnight adjustment. [The audit](OMF-C-RESTORATION.md) records the emitted producer/path contracts.

Three whole-module variants emit 128/142/139. The third makes the first 102 bytes exact but folds the wrap result into EAX. A separate isolated register-result fixture then reproduces the complete 40-byte tail and both contexts' relocation records by consuming the actual initialized EDX branch output. Only after that new evidence does a new complete-source trial qualify all 142 bytes. No partial fixture or close variant receives credit. The independent GUS address group remains stopped at 257/258/261.

This accepted interval adds 284 C bytes in 1242 active seconds, including prior publication/CI observation, stopped GUS probes, the isolated clock question and full integration. The latest three intervals contain 522 C bytes in 6190 active seconds, anchored at 2026-12-02T17:18:49+00:00, excluding 0 pause seconds. The recorded linear estimate is **173.1 continuous active days** remaining (previously 445.8); the latest interval gives 63.9 days. The estimate remains highly uncertain and includes opaque CODE and failed research. Weekly usage was 32% at the start, within the <1% / >95% thresholds. CI for preceding commit `1eb110b` remains absent; no CI success is claimed.

## Stream initialization production conversion (2026-12-02T18:41:17+00:00)

**Corrected 2026-12-02T19:13:19+00:00:** the pure-C qualification below is withdrawn for the known returning-fatal path; current credit is 114 C / 5 authored bytes per release. Historical measurements remain visible.

The complete 119-byte CRT stream initializer now comes from `src/runtime/rtifile.c` in the production build: **119 C instruction bytes per release, no authored assembly**. The pinned object is `initfile-e9708d9ffebf.obj`; both complete payloads, all 11 OMF fixups and eight LE sites per release qualify. Full acceptance passes 75 tests and both original executable sizes/SHA-256 values; doctor confirms current identities. Compiler sessions were serialized, windowless and terminated; gameplay smoke was skipped.

There are now 112 registered compiler units: 111 retail / 112 update placements, with 191/192 complete routine entries. Ninety-eight units contain no authored instructions; mixed-unit counts remain 13/14. Historical sections are 76/77 with 148/149 entries, plus 43 native-source entries per image. Credited C is **22,099 bytes** across both releases. The original 48-byte error message remains original DATA and receives no C credit.

| Release | Assembly including inline | Restored C | Assembly / source-owned instructions | Known assembly / all code | Opaque CODE / all code |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 317,326 bytes | 11,051 bytes | 96.634661% | 49.013781% | 49.279295% |
| update | 306,451 bytes | 11,048 bytes | 96.520304% | 48.142941% | 50.121437% |

Standalone assembly remains 317,176/306,299 bytes; authored inline remains 150/152. Opaque CODE falls to 319,045 bytes per release. The source-owned instruction denominator grows to 328,377/317,499. Including opaque code, all still-unconverted instruction bytes are 98.293076% / 98.264378% of all code. Shared-engine research remains unregistered.

The original iob object is exactly 520 bytes: twenty 26-byte records, with initial flags 1,2,2,3,2 followed by a zero sentinel. The masked record-2 flag publication and link initialization retain their native order. Register-only AH/DL/ECX declarations consume initialized values and contain no instructions. The actual fatal helper may return after a handled debugger trap; its native NULL-store continuation is outside valid-storage operation. The C retains the ordinary call and continuation without a false noreturn declaration or invented recovery. [The audit](OMF-C-RESTORATION.md) states these bounds and contracts.

This accepted interval adds 238 C bytes in 1069 active seconds, including previous publication, stopped absolute-value/detector trials, exact integration and verification. The latest three intervals include the zero-credit research: 238 C bytes in 7265 active seconds, anchored at 2026-12-02T16:40:12+00:00, with 0 pause seconds excluded. The recorded linear estimate is **445.8 continuous active days** remaining (previously 909.2); the latest interval alone gives 65.6 days. These estimates remain highly uncertain and include opaque CODE. Weekly usage was 30% at the start, within the <1% / >95% thresholds.

## Engine word-output checkpoint (2026-12-02T18:23:28+00:00)

Fifteen engine `koutpw` calls now use the pinned C `outpw` intrinsic in the qualified research profile. The authored body is removed, both arguments evaluate once, and 30 existing instruction bytes per release are compiler-generated. The complete 119,771-byte engine, every definition/fixup, owned DATA/BSS and both bound placements remain exact. [The new ledger](SHARED-ENGINE-INTRINSICS.json) distinguishes those sites from word outputs still authored in other VGA helpers. The engine remains unregistered; caller semantic review and the full site audit are still open, so these 30 bytes receive no production C credit.

The same-profile native preprocessor now parses all 15 calls as `outpw`. Authored aux occurrences drop from 202 to 201 and direct authored calls from 1046 to 1031. Original seed blobs, adapted inputs, compiler flags and preprocessor/line-object identity are checked. Stale macro-header maps reject. The six prior slope spans were reaffirmed against unchanged source/declarations/CODE. The multiply candidate and three byte-output variants remain stopped; no byte-order or clobber exception was introduced.

Full acceptance passes **75 tests**, both original executable sizes/SHA-256 values, LE records and doctor. Compiler sessions were serialized, windowless and terminated. Gameplay smoke was skipped.

Production assembly including inline remains **96.669693% retail / 96.556494% update** of source-owned instructions; opaque CODE remains **49.297676% / 50.140132%** of all code. Credited C remains 21,861 bytes across both releases. This interval took 3879 active seconds; no candidate-only bytes enter the production slope. The fallback window has 182 C bytes in 11328 active seconds across 6 intervals, excluding 51880 verified pause seconds. Linear extrapolation is approximately **909.2 continuous active days** remaining (previously 597.9), with high uncertainty; the latest interval has no finite production throughput estimate. Weekly usage was 27% at the start, within the <1% / >95% thresholds.

## Engine authored-site checkpoint (2026-12-02T17:18:49+00:00)

A runtime-identical native `/d1` build now supplies 5,175 validated line records. The AST map retains 245 aux occurrences, 202 authored occurrences and both duplicate declarations. Its 104 authored call names have 1,046 direct calls: 725 candidate line offsets, 281 without matching records and 40 in headers without verified file attribution. Missing calls/lines do not establish non-emission, and line spans do not establish authored boundaries. [The refreshed evidence](SHARED-ENGINE-REVIEW.json) records every category without C credit.

[The first manual site ledger](SHARED-ENGINE-SITES.json) reviews six ceiling/floor helper spans (138 authored bytes), complete fixups/internal branches, initialized register/table contracts and their shared 24-byte frame/epilogue. It is a partial research ledger, not a production inline audit; those bytes remain within opaque CODE and are not double-counted. The legacy pragma detector now recognizes authored bodies at EOF and continued lines without semicolons. All 111 registered classifications remain unchanged.

Full validation passes **72 tests**, both original executable sizes/SHA-256 values, LE serialization and doctor. Every compiler session was serialized, windowless and terminated; gameplay smoke was skipped. `/d1+` remains rejected because it changes CODE to 114,086 bytes.

Production assembly including inline remains **96.669693% retail / 96.556494% update** of source-owned instructions, with opaque CODE **49.297676% / 50.140132%** of all code. Restored C remains 21,861 bytes across both releases. This zero-credit interval took 2317 active seconds. The recorded fallback window extends through the latest positive conversion: 182 C bytes in 7449 active seconds across 5 intervals, excluding 51880 verified pause seconds. Linear extrapolation is approximately **597.9 continuous active days** remaining (previously 411.9); the latest research interval alone has no finite estimate. This highly uncertain slope includes the real audit time. Weekly usage was 24% at the start, within the <1% / >95% thresholds.

## Geometry arithmetic checkpoint (2026-12-02T16:40:12+00:00)

The shared engine now has 29 scoped expression rewrites across seven functions, including 27 new rows. `inside` uses defined wrapped coordinate differences; all five slope functions normalize differences, square/sum products, negation, fixed shifts and height arithmetic. The pinned compiler's implementation-defined signed32 conversion is checked in a separate module by compile-time width/endpoint assertions and an entire dynamic identity body of RET. All original engine sections, definitions, fixups, DATA/BSS ownership and both bound CODE/LE placements still match. Geometry bounds, helper contracts and emitted inline-site review remain open; no engine C coverage is credited. [Evidence](SHARED-ENGINE-REVIEW.json).

Full acceptance passes **65 tests**, both executable sizes/SHA-256 values, LE serialization and doctor. Compiler sessions ran serially and windowlessly, terminated before each next launch; game smoke was skipped. The mask-only variant and the global typedef variant remain rejected, with no weakened byte, definition or storage gate.

Assembly including inline remains **96.669693% retail / 96.556494% update** of source-owned instructions. Opaque historical CODE remains **49.297676% / 50.140132%** of all code. Restored C remains 21,861 bytes across both releases. This interval took 1312 active seconds and adds zero registered C bytes, so its latest-interval estimate is not finite. Under the recorded fallback policy, the three zero-gain research intervals require extending through the latest positive conversion: 182 C bytes in 5132 active seconds across 4 intervals, excluding 51880 verified pause seconds. Linear extrapolation is approximately **411.9 continuous active days** remaining (previously 306.6), with high uncertainty. Weekly usage was 23% at the start, within the <1% / >95% thresholds.

## Engine BSS ownership checkpoint (2026-12-02T16:18:20+00:00)

The complete shared engine now passes the production BSS ownership validator in both releases. Its 1,175,469-byte zero extent, all 285 public/private definitions and 273 independent bound-symbol base proofs match; each extent lies inside the original LE virtual object and wholly beyond file-backed pages. Both initialized DATA sections and every CODE byte/LE site still compare equal. [The evidence](SHARED-ENGINE-REVIEW.json) pins the current validator hashes. This removes the BSS framework gap; engine arithmetic/pointer/bounds review and authored-site mapping remain open, with no new registration or C credit.

Full verification passes **63 tests**, both original executable sizes/SHA-256 values, LE serialization and doctor. Compiler sessions ran serially and windowlessly, and all EPB DOSBox processes terminated. Gameplay smoke was skipped. A distinct GUS multiply lifetime candidate emits 106 rather than 102 bytes with an extra ESI save/copy and is stopped without credit.

Assembly including inline remains **96.669693% retail / 96.556494% update** of source-owned instructions; opaque CODE remains **49.297676% / 50.140132%** of all code. Restored C remains 21,861 bytes across both releases. This interval adds zero C bytes in 851 active seconds. The latest three completed intervals give 182 C bytes in 3820 active seconds, excluding 51880 verified pause seconds. Linear extrapolation is approximately **306.6 continuous active days** remaining (previously 226.0); the latest interval alone has no finite estimate. These are uncertain measured slopes, not a promise that all hardware instructions can become C. Weekly usage was 22% at the start, within the <1% / >95% thresholds.

## Shared engine research checkpoint (2026-12-02T16:04:09+00:00)

Two defined arithmetic rewrites now reproduce the complete engine: unsigned negation in `getangle` and an unsigned wrapping determinant in `inside`. All five sections, 355 publics, 480 external entries, 6,367 OMF fixups and both placements' 5,788 LE sites compare equal. These are reviewed expressions within an unreviewed module; there is no new production registration or C-byte credit. The [research inventory and qualification](SHARED-ENGINE-REVIEW.json) record the evidence, and [source references](BUILD-SOURCE-REFERENCES.md) describe reproduction.

The native preprocessed source parses into 140 functions (126 engine, 14 VESA helpers), with 4,404 binary arithmetic expressions including 800 shifts. The inventory records every syntax adapter, all 245 aux declarations, 18 packing pragmas, calls and memory operations. Counts identify review work, not defects or emitted assembly bytes. Emitted inline sites and the engine's 1,175,469-byte BSS ownership remain separate acceptance gates. Full regression validation passes 54 tests, both whole executable hashes and LE serialization; doctor confirms fresh identities. No gameplay smoke ran, and each EPB compiler process terminated before the next session.

Accepted assembly including authored inline remains **96.669693% retail / 96.556494% update** of source-owned instructions. Opaque historical CODE remains 49.297676% / 50.140132% of all code and receives no C credit. Total restored C remains 21,861 bytes across both releases.

This zero-credit research interval took 1881 active seconds after excluding the verified 51,880-second pause. The last three intervals now cover 316 restored C bytes in 4890 active seconds, anchored at 2026-12-02T00:17:59+00:00. Linear extrapolation is approximately **226.0 continuous active days** remaining, versus 143.5 at the last accepted conversion. This interval alone has no finite estimate because it adds zero registered C bytes. The [history](C-RESTORATION-HISTORY.json) retains raw goal accounting used to infer the pause boundary and explicitly distinguishes this research checkpoint from accepted conversions. Weekly usage is 21%, within the current <1% / >95% pause thresholds.

## Previous production conversion (2026-12-02T01:08:08+00:00)

Observed 2026-12-02T01:08:08+00:00. There are 111 registered compiler units: 110 active placements in retail and 111 in update, restoring 190/191 complete routine entries respectively. This batch restores the complete 102-byte GUS digital-pause section: 91 C instruction bytes and 11 explicitly authored bytes per release. Totals are 10,932/10,929 C bytes. Ninety-seven units contain no authored instructions; retail has thirteen audited mixed units and update fourteen.

| Release | Source assembly including inline | Restored C | Assembly / source-owned instructions | Known assembly / code plus opaque | Opaque historical CODE |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 317,326 bytes | 10,932 bytes | 96.669693% | 49.013781% | 49.297676% |
| update | 306,451 bytes | 10,929 bytes | 96.556494% | 48.142941% | 50.140132% |

Standalone assembly remains 317,176/306,299 bytes. Authored inline totals are 150 bytes retail and 152 update. This batch removes 102 opaque bytes per release, assigning 91 to C and 11 to assembly, without data/padding. Historical C totals 8,749/8,776, included above: 75/76 complete historical sections and 147/148 routine entries, plus 43 native-source entries in each image. Update-only getch retains no retail credit. Tables/padding are excluded; unregistered historical CODE/startup remains opaque, and the DOS stub is outside the LE audit.

The actual digital status object is 7,072 bytes: 32 records of stride 221. The original local DMA symbols begin at 7072/7074/7075 and are separate objects. The pause API retains its native valid initialized-slot domain 0..31; no new bounds guard or widened object is invented. C preserves both ordered stores to flag byte0, then the byte62 update, original port selection and change-voice call with zero. AH/DL/DH read only initialized byte fields. The full EAX port read follows a complete zero plus AX assignment, and the full ECX voice read follows its complete assignment.

Three authored sites total 11 bytes: multiply at 8..13 (six), PUSHF16/CLI at 14..16 (three) and POPF16 at 92..93 (two). The two flag primitives declare ESP changes explicitly and balance -2/+2 around a fixed EBP frame. Child calls use registers and balance their own stack; no C memory access is ESP-relative while biased, and every normal path restores the saved word before the epilogue. Complete source/declaration/code/range pins and independent instruction/site/fixup audits freeze this distinction. No authored bytes receive C credit. [The restoration audit](OMF-C-RESTORATION.md) records the full contracts.

Normal exact acceptance rebuilds and passes both pinned whole executable sizes/SHA-256 values and LE serialization. Both raw 102-byte sections, all ten normalized OMF fixups and all six LE sites per release match. Doctor confirms current identities. Tooling is unchanged since the preceding 43-test full gate. Compiler sessions were serialized, windowless and terminated; gameplay smoke was skipped. Weekly usage was 89% at the start and 90% before integration, within the user's strict greater-than 90 pause threshold.

The first complete candidate emits 105 bytes with unnecessary AL/DL transfers. Actual AH/DL/DH result phases recover 102 with only the multiply source operand differing at+9 (EAX versus native ECX). Explicitly counting that six-byte multiply yields exact 102. The remaining C-operand-selection question is recorded in [unresolved attempts](C-RESTORATION-ATTEMPTS.md); no near-match exception or false clobber is used. Earlier fill/query groups remain unregistered. [Shared-source research](BUILD-SOURCE-REFERENCES.md) still includes qualified Duke MPU-401/DPMI and unqualified DMA/engine leads; similarity alone earns no credit.

The [timestamped history](C-RESTORATION-HISTORY.json) records accepted completions and validation snapshots. This interval adds 182 C bytes across both releases in 1088 seconds, including real storage/helper derivation, bounded byte/operand variants, complete bounds/register/stack/fixup audits and production verification. It exposes 22 authored bytes from 204 formerly opaque bytes. Remaining-time calculations include standalone assembly, authored inline, unaudited mixed risk and opaque CODE. The rolling three-interval slope is 382 C bytes in 3752 seconds, anchored at 2026-12-02T00:05:36+00:00. Linear extrapolation gives approximately **143.5 days of continuous work**, compared with the previous 134.8-day estimate. The latest interval alone projects 87.3 days. These uncertain projections include failed research; shared-source modules, compiler blockers and irreducible hardware instructions can sharply change the slope.

The preceding publication passed [GitHub build verification](https://github.com/fgsfds/EPB-RE/actions/runs/46782501929) for `8a2d12f2b61db05f2dbf670762aca877f524a119`. Each new push requires observation of its own exact SHA.
