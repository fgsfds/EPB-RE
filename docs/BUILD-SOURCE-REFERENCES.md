# Historical Build Engine references

Inherited research starting points from Fate-RE:

- https://github.com/fabiensanglard/vanilla_duke3D
- https://github.com/NBlood/Redneck-Rampage-RE/
- https://github.com/videogamepreservation/dukenukem3d
- https://github.com/commercial-game-sources/duke_nukem_3d
- https://github.com/NBlood/Blood-RE

Use these for historical algorithms, types and compiler idioms. Preserve attribution and applicable licenses. These are research references, not pinned build dependencies or a claim that each source matches EPB. Record the exact revision and relevant findings when used. Consult EPB's existing `reconstruction.md` and OMF layout provenance before repeating object research. Exact bytes and LE relocations in both pinned EPB executables remain authoritative.

## Direct shared-source check (2026-12-01)

Checked the original Duke/Build tree at [`fabiensanglard/vanilla_duke3D` revision `05ba48edb2da5b3256736039b03a853e1ea0ceef`](https://github.com/fabiensanglard/vanilla_duke3D/tree/05ba48edb2da5b3256736039b03a853e1ea0ceef) and [`NBlood/Redneck-Rampage-RE` revision `4109fb04260eaaddf9ccfcd5ef42bcd355b5f353`](https://github.com/NBlood/Redneck-Rampage-RE/tree/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353).

The C bodies of `printext256`, `getangle`, `inside`, `updatesector`, `getceilzofslope`, `getflorzofslope`, `insertsprite` and `deletesprite` are identical between [Duke's `SRC/ENGINE.C`](https://github.com/fabiensanglard/vanilla_duke3D/blob/05ba48edb2da5b3256736039b03a853e1ea0ceef/SRC/ENGINE.C) and [Redneck's `enginerr/ENGINE.C`](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/enginerr/ENGINE.C), after removing comments/whitespace. This is a source comparison, not a claim that either whole source file is identical to EPB's game code. The shared `printext256` signature also confirms short color fields and a byte font-size field; the EPB caller adapter uses the observed promoted register words.

A direct binary-section check provides a stronger engine lead:

| Input | Whole-file identity/size |
| --- | --- |
| EPB pinned `engine.c-2d2fe0814835.obj` | SHA-256 `2d2fe08148359770d6f839cfd7919dacfdc83957c5947efb26eca2110b9afee4`; 197,106 bytes |
| Published [Redneck `enginerr/ENGINE.OBJ`](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/enginerr/ENGINE.OBJ) | Git blob SHA-1 `c8cfc86396b2b3360e1db1c4322b3df4c27e0491`; 197,095 bytes |

Both have a 119,771-byte `_TEXT`/`CODE` section with SHA-256 `ee5a1046f35c42d7982a2662f8f0d37de043960005ede39acf9280495acc638b`. The published object was read through the GitHub connector as base64 and independently decoded as checksum-checked OMF SEGDEF/LEDATA records; the local object used `tools/omf_sections.py`. Object-wide identity does not match. External symbols, relocation tuples, data sections and compilation from the accompanying source remain separate checks; this result does not establish their equality or replace the EPB oracle.

Redneck's pinned [`enginerr/MAKEFILE`](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/enginerr/MAKEFILE) specifies `wcc386 engine /4r /s /or`. It is a concrete starting point for compiling the shared engine rather than translating each engine routine from scratch. Compiler identity, headers, inline pragmas and all EPB relocation bindings still need qualification. Preserve Ken Silverman's attribution and the accompanying [Build license](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/enginerr/BUILDLIC.TXT) when source is brought into the checkout. No C restoration credit is assigned merely for this source or object match.

## Fresh compiler qualification (2026-12-01)

The accompanying source now reproduces EPB's engine with the pinned Watcom 10.5 compiler, not only the published Redneck object. All five raw sections (including BSS), all 355 public entries, 480 external-index entries and 6,367 OMF fixups compare equal. The complete linked CODE payload and all 5,788 LE sites also compare equal independently at both retail and update placements. The two placed DATA sections match as well. Whole object files differ in metadata and are not asserted identical.

[Machine-readable evidence](SHARED-ENGINE-QUALIFICATION.json) records section hashes, placed payload hashes, source Git blob identities and compiler identities. [The repeatable qualifier](../tools/qualify_shared_engine.py) pins all six upstream source/license/makefile blobs, preserves every staged source/header/tool hash, compiles in a new retained scratch directory using the shared exclusive windowless DOSBox runner, checks input stability, and fails on any raw-section, public, external, OMF-fixup or bound LE mismatch. Original compiler headers are provided separately; this does not redistribute them.

Example from the checkout (Python 3.10+):

```text
python tools/qualify_shared_engine.py --sources work/shared-engine/upstream --headers <original-watcom-10.5-H-directory>
```

Fetch the six `enginerr` files listed in `SOURCE_BLOBS` at the pinned revision. Preserve original bytes. The GitHub connector currently transcodes non-ASCII Latin-1 bytes in ENGINE.C and BUILD.H to UTF-8 even when base64 is requested. Reversing that text transcode is acceptable only after the recovered bytes reproduce the exact pinned Git blob SHA-1; the qualifier independently enforces this check. The line-drawing bytes occur in comments. A first compile of transcoded comments also matched, but the recorded final result uses original byte-verified source files.

This establishes a reproducible historical compiler baseline, with no production replacement or C coverage credit yet. The source and headers contain handwritten assembly pragmas (for example signed multiply/divide and hardware access), and the historical C requires a defined-arithmetic audit. Next: preserve this exact compiler baseline while normalizing those operations and auditing instruction/table/inline ranges before complete-section registration. Until then the engine stays in the opaque historical category. Bringing its complete unreviewed source into production and counting every byte as C would give misleading restoration percentages.

## Shared game diagnostic source (2026-12-01)

The eleven-line `coords(short)` routine is present in [Duke GAME.C](https://github.com/videogamepreservation/dukenukem3d/blob/ef609159bd352985a0c63734a11241d86c873fe5/source/GAME.C), at revision `ef609159bd352985a0c63734a11241d86c873fe5` (file Git blob `154460e100c45c464a88ba229bd80a1261070783`). It has EPB's eleven format labels, x=250, row increments through 71 and cooperative/multiplayer offset condition. Redneck's pinned game2.c (blob `c84150c482111a3d6ca0be7bb599336a417529fe`) instead has seven rows, x=274 and no cooperative-mode guard. Duke is the stronger source lead for this routine.

The source labels `AM` as `ammo_amount[GROW_WEAPON]`, with GROW_WEAPON=11 in [DUKE3D.H](https://github.com/videogamepreservation/dukenukem3d/blob/ef609159bd352985a0c63734a11241d86c873fe5/source/DUKE3D.H) (blob `503e128332171667038fa4db924e438140d04de9`), rather than aim_mode. This corrects the source-reference hypothesis; EPB's field identity still needs an independent layout check. The isolated published player record, with MAX_WEAPONS=12, int32 mapped to 32-bit long and pinned compiler default layout, measures 911 bytes; EPB's pinned stride is 1014. Do not import this full record as an EPB layout. The exact C body/reference and compiler layout probe are retained under ignored `work/shared-coords/`.

A new prototype-only probe using short color arguments from the engine source emits 777 versus 713 bytes and does not qualify. Keep the observed EPB caller ABI, prior compilable baseline and original field bindings until a complete defined C candidate passes both probes. No game-source body is promoted or credited from this comparison. Any future source import must preserve the upstream attribution and license.

## Production-qualified AudioLib MPU-401 source (2026-12-01)

Duke's pinned [audiolib/SOURCE/MPU401.C](https://github.com/videogamepreservation/dukenukem3d/blob/ef609159bd352985a0c63734a11241d86c873fe5/audiolib/SOURCE/MPU401.C), Git blob `e812b70e3c46c14e540fc2872c70ac294c0b3da8`, provides a complete production-qualified module. Recovered original bytes independently reproduce that Git blob hash. Watcom 10.5 `/5r /s /ot /ol /or /bt=dos /mf /r`, exact original intrinsic declarations, unsigned port wrap and explicit existing rollback calls reproduce all 605 CODE bytes, all 17 public/local definitions, all 51 OMF fixups, both DATA sections and all 20 LE sites at both EPB placements. Both complete executable hashes pass. This restores 584 C instruction bytes per release; 21 alignment bytes receive no C credit. The empty lock marker shares an existing return and is not double-counted.

The adapted [production source and GPL attribution](../src/audio/SOURCE.md) preserve James R. Dose / Apogee notices and the supplied license. Its nine-byte command-option literal and eight-byte initialized globals pass strict original-data identity gates. All port instructions come from compiler intrinsics; no handwritten instruction bodies are imported. [The complete audit](OMF-C-RESTORATION.md) records arithmetic, ABI, ownership and padding contracts. This is an accepted whole-module source reuse, distinct from the still-unregistered shared engine baseline.

## DMA AudioLib research baseline (2026-12-01, unaccepted)

Pinned [DMA.C](https://github.com/videogamepreservation/dukenukem3d/blob/ef609159bd352985a0c63734a11241d86c873fe5/audiolib/SOURCE/DMA.C) and [DMA.H](https://github.com/videogamepreservation/dukenukem3d/blob/ef609159bd352985a0c63734a11241d86c873fe5/audiolib/SOURCE/DMA.H) have independently verified Git blobs `6a05872c30f98f8dcca61d9eb3b8f0dd547b268a` and `f68d4ea2e5818f420e631ac60c76691479cd4118`. Their 8-by-32-byte port table matches EPB exactly. The source is a concrete lead for all six routines; EPB also preserves a saved error code during lookup, and its 100-byte literal block has observed nonzero inter-string bytes that require explicit ownership rather than newly generated padding.

A source-only bounded candidate using compiler port intrinsics, defined length wrapping and two complete CODE segments reaches all original entries and the complete 931-byte size. Four complete routine payloads independently match both placements, but setup/count allocation and scheduling still fail. A separate single-section 935-byte baseline matches the native count body's 107 bytes but fails the complete section. Neither is registered or credited. [The unresolved attempt](C-RESTORATION-ATTEMPTS.md) records stable sources, failed groups and next hypotheses. Original source/license notices remain in scratch; any future production import must preserve the same GPL attribution practice as MPU-401.

## DPMI wrapper source lead (2026-12-01)

Duke AudioLib [DPMI.C](https://github.com/videogamepreservation/dukenukem3d/blob/ef609159bd352985a0c63734a11241d86c873fe5/audiolib/SOURCE/DPMI.C) and [DPMI.H](https://github.com/videogamepreservation/dukenukem3d/blob/ef609159bd352985a0c63734a11241d86c873fe5/audiolib/SOURCE/DPMI.H) are pinned to commit `ef609159bd352985a0c63734a11241d86c873fe5`, Git blobs `ea87f517bf4aca3c9d16642b680649e72de73d2a` and `8f851ec52ccee07d90c1fc21c89e62f5a16d905c`. The original 5,580-byte C file is recovered under ignored `work/omf-dpmi/upstream/DPMI-original.C` and independently reproduces its Git blob hash. James R. Dose / Apogee notices and GPL terms are retained. Its code identifies the real-mode vector/procedure and memory-lock algorithms in EPB's complete 410-byte DPMI section; EPB's ordering and register phases still require exact recovery. The donor header's authored DOS-memory allocation pragmas are not imported into the candidate, and those header pragmas are not added to production. The complete DPMI module now qualifies separately with 394 compiler-C instruction bytes and one seven-byte authored store per release, plus nine padding bytes. Source similarity alone did not establish that result: all 410 bytes, normalized OMF fixups and LE records match both releases, with the authored span explicitly audited and excluded from C credit. Modified source, notices, dated adaptation and license attribution are under src/audio.

## Defined arithmetic review checkpoint (2026-12-02)

`tools/audit_shared_engine.py` parses native Watcom `/pl` output using the optional research dependency pycparser (observed version 3.12). It verifies the staged original source/header/tool snapshot and all six upstream Git blobs, preserves native source coordinates, and records every removed pragma/qualifier and analysis-only segmented-pointer adapter. The complete ignored report is 3.6 MB; the [committed summary](SHARED-ENGINE-REVIEW.json) retains per-function counts, source/parser/tool hashes and limitations. All functions remain unreviewed. The analysis view must never be compiled; replacing segmented syntax with a comma only enables syntax inventory and proves no pointer or ABI semantics.

The baseline inventory covers 126 `engine.c` functions and 14 `ves2.h` functions, with 4,404 binary arithmetic operations (406 left shifts, 394 right shifts, 22 divisions and 14 remainders), 3,653 array accesses, 1,641 calls, 445 casts, 472 compound assignments, 545 pointer operations and 794 unary arithmetic operations. These overlapping syntax counts are not defect counts. All 245 aux pragmas, including unused declarations, plus 18 packing and two intrinsic pragmas are inventoried without inferring emitted instruction counts.

Two actual research-source rewrites are preserved in `tools/shared_engine_safety.py`. `getangle` compares unsigned representations with `0UL-(unsigned long)yvect`, avoiding signed negation of LONG_MIN. `inside` converts each determinant operand to unsigned before its products and subtraction; the result flows directly into unsigned `cnt`. Neither needs a conversion back to signed. Boundary tests cover LONG_MIN and the determinant's overflowing products; the algebra is modulo 2^32. Earlier coordinate differences, array bounds, shifts and auxiliary contracts still require review. This is not a safety claim for either complete function.

The qualifier's opt-in `--defined-arithmetic` mode first verifies untouched upstream blobs, copies sources, applies each reviewed original site exactly once, records the changed source and adapter hashes, then recompiles and compares the entire engine. The two-site candidate passes all five raw sections, all definitions/external indexes/fixups and both complete linked placements. Object metadata can differ. The 119,771-byte CODE section hash remains `ee5a1046f35c42d7982a2662f8f0d37de043960005ede39acf9280495acc638b`. No production replacement or C credit is assigned. The 1,175,469-byte BSS ownership gate is qualified below; source semantics and the manual emitted-inline-site audit remain open.

```text
python tools/qualify_shared_engine.py --sources work/shared-engine/upstream --headers <original-watcom-10.5-H-directory> --defined-arithmetic
python tools/audit_shared_engine.py --preprocessed <native-pl-output> --input-manifest <original-inputs.json> --output work/engine-audit/inventory.json
```

Generate native `/pl` text in a separate retained build using the original pinned inputs and the exclusive windowless runner; Watcom's `/fo=engine.obj` then names a text output, not an OMF object. Preserve the raw text hash and use its staged directory for verification against the original compiler input manifest. The preprocessed configuration is the original source; the two adapted expressions are recorded separately in the qualification evidence. Original source/license bytes remain untouched under `work/shared-engine/upstream`.

## Engine BSS ownership qualification (2026-12-02)

The production ownership validator now supports explicit historical `bss_sections` mappings. A fresh `--defined-arithmetic` engine rebuild passes that gate with the complete 285-entry BSS definition table, including 97 private definitions. Its 273 bound native definitions independently agree on object 3 offsets 1,209,828 retail and 1,805,556 update. Each 1,175,469-byte extent is wholly beyond the object's 21 file-backed pages and fits its original virtual size. Both initialized DATA sections also pass their existing gates (340-byte CONST and 464-byte DATA, with 48 public/private DATA definitions). Full CODE linkage still matches every byte and all 5,788 LE sites in each release.

[The refreshed evidence](SHARED-ENGINE-REVIEW.json) pins the ownership verifier hashes. The qualifier loads the pinned native object's private definitions, derives all available base proofs, calls the same ownership validator used by production binding, then links with the proved segment bases and checks the complete result. Regression tests mutate BSS extents, zero initialization, private definitions, base/symbol bindings, mappings and LE bounds while leaving CODE unchanged; each mutation must fail. This closes the framework's BSS placement gap without importing unreviewed engine source or assigning C credit. Source arithmetic/pointer/bounds review and explicit emitted-inline-site mapping remain required before full engine registration.

## Geometry arithmetic normalization (2026-12-02)

The opt-in adapter now records 29 exact, function-scoped expression rows across seven functions: `getangle`, `inside`, `getceilzofslope`, `getflorzofslope`, `getzsofslope`, `alignceilslope` and `alignflorslope`. Twenty-seven rows are new. In `inside`, all four coordinate differences now subtract as unsigned words before explicit target signed conversion; the determinant already uses unsigned products/subtraction. The five slope routines similarly normalize coordinate differences, squared-distance sums, negation, fixed shifts by 5/8 and final height arithmetic. No signed overflow or signed left shift is used for these wrapped operations. This is a partial arithmetic review, not acceptance of complete functions or of their pointer/helper contracts.

The conversion back to signed is explicitly **implementation-defined target behavior**, verified for pinned Watcom DOS. A separate `wordmod.c` asserts 32-bit long/unsigned/int, 16-bit short, two's complement and LONG_MIN/-1 conversion endpoints. Its complete dynamic unsigned-to-signed function must compile to the single RET byte with the original word returned unchanged, no fixups or storage. The qualifier checks both compiler logs, source/tool stability, that identity proof, the full engine and all owned storage. This does not claim portable signed conversion behavior.

The mask-only `inside` candidate is stopped at 119,783 versus 119,771 CODE bytes: TEST-immediate and a stack slot replace the original signed tests. A later candidate with all geometry rewrites has identical CODE but fails the public/BSS definition gate after adding a global typedef assertion: for example `_umost` moves from BSS+177664 to+184064. Removing that new global declaration restores every native definition and the full engine match. Keep model checks in a separate module; do not weaken the BSS or public gate merely because CODE bytes match. Both failed sources/objects/logs remain under `work/engine-audit/`.

The final retained build is `work/shared-engine/compile-20261202T163742514836Z`; all five sections, 355 global publics, 480 external entries, 6,367 fixups, 285 BSS definitions and both complete bound CODE/LE placements match. The adapter must find each original expression exactly once inside its named pinned function, so a matching expression in another function cannot qualify it. The baseline AST inventory still describes untouched upstream source; [the review evidence](SHARED-ENGINE-REVIEW.json) separately records the adaptations and remaining geometry/helper contracts. Build attribution and the unchanged license are retained in `tools/shared_engine_safety.py` and `tools/data/BUILDLIC.TXT`. No production engine registration or C credit is assigned.

## Native aux call map and first manual sites (2026-12-02)

A fresh `--defined-arithmetic --line-info` build with native `/d1` preserves all five engine sections, all public/private definitions and fixups, complete DATA/BSS ownership and both bound CODE/LE placements. It emits 5,175 module-level LINNUM rows, decoded with validated 16/32-bit offset forms, encoded indices, record checksums/bounds and section extents. `/d1+` is stopped: CODE shrinks from 119771 to 114086 bytes with a first difference at+2, and definitions/fixups change; its metadata cannot stand in for the original runtime layout. All trial inputs/objects/logs are retained under `work/engine-audit/`.

The complete active inventory contains 245 aux occurrences with 243 names: 202 authored occurrences (200 names), including identical duplicate `setvmode` and `copybufbyte` declarations. There are 104 directly called authored names and 1,046 direct calls. Ninety-six authored names have no direct AST call, but that is not proof of no emitted code. No non-call authored identifier use was found in this configuration. Native records provide candidate offsets for 725 calls; 281 have no matching line record, and 40 are in headers not identified by `/d1`. Every candidate and missing case remains unreviewed. The ignored full map is reproducible with:

```text
python tools/qualify_shared_engine.py --sources work/shared-engine/upstream --headers <original-watcom-10.5-H-directory> --defined-arithmetic --line-info
python tools/audit_shared_engine.py --preprocessed <native-pl-output> --input-manifest <original-inputs.json> --line-object <new-build>/engine.obj --output work/engine-audit/inline-map.json
```

[The partial manual ledger](SHARED-ENGINE-SITES.json) pins six actual authored ranges in `getceilzofslope` and `getflorzofslope`: a 47-byte nsqrtasm, an 18-byte dmulscale3 and a 4-byte scale in each body (138 bytes total). Full disassembly and source-body inspection establish those boundaries; both nsqrt branches remain inside the range, and all three table fixups fit completely inside it. The full floor body differs from the ceiling body only in sector field displacements and distances to their existing shared epilogue. The ledger also pins that epilogue and its actual 24-byte stack frame. Neither the line offsets nor byte-pattern counts are used as automatic authorship proof.

The square-root helper has a conditional memory/register proof: initialized shlookup fields keep both table indices in bounds, ensure EAX is at most 4095 before MOV AX, and therefore produce a fully initialized 0..65535 result while clobbering only EAX/EBX/ECX. Initialization ordering and geometric/division caller domains still need proof. These 138 reviewed bytes remain part of opaque historical CODE and are not added to production authored totals or counted twice. The line map and this partial ledger grant no C credit.

A concrete detector bug was fixed during this review: `#pragma aux f = "cli"` at EOF previously returned no inline risk because it lacked a semicolon. Logical-line detection now recognizes that body and native continuations; unsupported legacy bodies still reject manual production credit. All 111 registered unit classifications and measured bytes remain unchanged.

## Compiler word-output substitution (2026-12-02)

The new `shared_engine_intrinsics.py` recipe replaces the `koutpw` authored body with an unused ABI-only declaration and a single-evaluation macro calling the pinned conio `outpw` intrinsic. All 15 current calls discard the result. A fresh full compile preserves 119771 CODE bytes, all 355 globals/473 total definitions, all 480 externals/6367 fixups, both initialized DATA sections, complete 285-entry BSS ownership and both executable placements. Fifteen manually identified OUT DX,AX sites (30 bytes per release) are now compiler-generated in the research candidate. [The intrinsic ledger](SHARED-ENGINE-INTRINSICS.json) records their source calls and machine producer contexts. Other setcolor16/drawpixel16/fillscreen16 word outputs remain authored; identical opcodes are not globally relabeled.

Fresh native preprocessing reflects the actual converted profile: 4408 binary arithmetic expressions, 611 casts and 790 unary arithmetic expressions, with 140 functions and 1641 calls unchanged. There are 201 authored aux occurrences/199 names, 103 directly called authored names and 1031 direct authored calls; the 15 converted calls now appear as ordinary outpw calls. The old baseline AST is not reused after a macro change. The new qualifier seeds the six byte-verified original blobs separately, reconstructs the exact adapted profile, emits same-filename preprocessor text to a separate output, and checks both its hash and staged inputs against the line object. Header/profile mismatches reject inventory association before it can suggest instruction sites.

```text
python tools/qualify_shared_engine.py --sources work/shared-engine/upstream --headers <original-watcom-10.5-H-directory> --defined-arithmetic --word-output-intrinsic --line-info --preprocess
python tools/audit_shared_engine.py --preprocessed <new-build>/engpp.obj --input-manifest <new-build>/inputs.json --line-object <new-build>/engine.obj --output work/engine-audit/word-intrinsic-map.json
```

The retained qualified build is `work/shared-engine/compile-20261202T174653730212Z`. The prior six slope-site pins were explicitly reaffirmed: the complete engine source, the three relevant authored declarations and all instruction bytes are unchanged; the new word-output macro is unused by those two routines. Caller arithmetic/geometry/helper contracts and the rest of the engine remain open. No production C bytes are credited for this profile.

## Intersection and rotation arithmetic/site checkpoint (2026-12-02)

The defined-arithmetic recipe now has52 scoped rows in10 functions. New lintersect/rintersect/rotatepoint rows normalize wrapped coordinate differences, determinants, negation and result additions while keeping signed comparisons. The matcher accepts their multiline signatures, fails ambiguous/missing sites and never crosses prototypes or another body. The refreshed native profile remains exact for all five sections,473 definitions, all6367 fixups, owned storage and both placements. Its native preprocessing hash is76ecdf9a4245dc0f8932d277c6966961628329c24b32cdf7d7869a81ac8a606a.

The manual ledger adds ten helper spans/92 bytes, totaling16 spans/230 authored bytes across five functions. Segment filtering proves the divscale24 quotient fits; ray divscale16 overflow remains an actual native IDIV fault. Rotation table indices/short coefficient widths and all three stack/shared-epilogue contexts are recorded. Prior slope bodies and all seven bodies containing15 intrinsic word-output calls are unchanged and re-pinned. This remains unregistered research with no production C credit; function caller/initialization/return and remaining engine review gates are still open. Reproduce with the existing qualifier command and audit the new retained profile work/shared-engine/compile-20261202T205707444260Z. Full regression acceptance passes77 tests and both fixed production executable identities.

## Clipping arithmetic and zero-authored-body checkpoint (2026-12-02)

The arithmetic recipe now has 70 scoped rows across twelve functions. Eighteen new clipping rows define unsigned32 distance doubling, translations, differences and products before the target signed32 interpretation. Each front-test product is converted separately before signed comparison. Grouping the common unsigned distance-minus-coordinate term preserves native allocation; the flattened first candidate emits 119774 rather than 119771 bytes and is rejected. The final profile passes every raw section, all 473 definitions, all fixups, storage ownership and both full placements.

Manual review covers the complete 235-byte clipinsidebox and 225-byte clipinsideboxline bodies with zero authored instructions. The latter has only frame/argument memory accesses and no helper calls; its all-word arithmetic, signed tests, return values and stack cleanup are reviewed locally. The former retains the separate caller/map requirement for wallnum and point2 within wall[8192]. Both body hashes, decodes and original wall layout are recorded under work/shared-engine/compile-20261202T211106097007Z and the manual ledger. All prior 16 authored spans/230 bytes and fifteen compiler word-output sites remain unchanged. Whole-engine registration and C credit remain zero pending the remaining integration/semantic/site review gates. Fresh preprocessing SHA-256 is 4da5d6cb6d3e243670c71cf17ceb47ed6704dc6210c91f26b9f397e0d13b75a6. Full production regression passes 77 tests and both fixed executable identities.

## Lookup initializer and all-word index bounds (2026-12-02)

`tools/review_engine_lookups.py` verifies the exact staged profile and native object before checking the pinned initksqrt/loadtables bodies and 35-byte integer-root primitive. A transcription of its signed JL and unsigned carry/SBB behavior agrees with independent math.isqrt for all 4096 actual initializer inputs. Root/counter bounds make every signed C shift/add in the initializer safe. All 4352 shift entries are written, and 4351 monotone input intervals cover all 2^32 downstream nsqrtasm inputs with indices inside the real tables and fully defined EAX before MOV AX. Table hashes represent expected initialized values, not zero image BSS.

The recorded loadtables path initializes roots/shifts before file I/O and sets tablesloaded afterward. API/caller ordering before this path remains open. The manual ledger adds the initializer's one 35-byte authored span and exact shared epilogue: 17 spans/265 bytes in six functions, plus two zero-authored clipping bodies. Three C-loop substitutions are rejected (119779/119791/119763 bytes, with a live-register semantic error in the third). The exact 70-row source profile remains intact and no production credit is granted. [The machine-readable local review](SHARED-ENGINE-LOOKUPS.json) retains source/byte/table hashes, all 473 definitions and both full object placements. Reproduce with:

```text
python tools/review_engine_lookups.py --build work/shared-engine/compile-20261202T211106097007Z --output work/engine-audit/lookup-review.json
```

Full regression acceptance passes 81 tests and both fixed production executable identities. The local review is not a general square-root emulator or proof that every engine caller obeys initialization order.

## Keepaway and ray-trace arithmetic/fault review (2026-12-02)

The recipe now has 87 scoped arithmetic rows in fourteen functions. Seventeen new rows define coordinate differences, determinants, point updates and signed Manhattan-distance comparisons without C overflow. The first complete profile reproduces every section, all 473 definitions, fixups, storage and both placements. Current retained profile: work/shared-engine/compile-20261202T215502916790Z.

Ten new manual spans add60 authored bytes: two ksgn, six klabs and two scale operations. All 27 spans/325 bytes have complete source/declaration/code/frame pins; two further complete clipping bodies have no authored instructions. klabs(INT_MIN) remains negative; ksgn returns the original -1/0/+1 word. Hardware IDIV overflow, possible keepaway nontermination, original retry limit and output aliases/store order remain unchanged. clipit[512] and its unchecked addclipline count require a separate producer/map or faithful-memory proof; no guard or narrowed native domain is invented.

The lookup initializer review and fifteen compiler word-output sites are reaffirmed unchanged for this profile. Running review_engine_lookups.py against this current profile verifies the same initialized-table hashes and all-word bounds. Older retained arithmetic profiles require their matching recipe revision; the current qualifier rebuilds the latest staged profile from the original six Git blobs. Full regression acceptance passes81 tests and both production identities. The engine remains unregistered with zero production credit pending the remaining whole-section review gates.

## Visibility arithmetic and native capacity counterexample (2026-12-02)

The arithmetic profile now has 96 rows in fifteen functions; nine new cansee rows retain complete engine/definition/fixup/storage/placement identity. Its four fixed-point spans add 28 authored bytes: manual totals are 31 spans/353 bytes in nine functions plus two zero-authored clipping bodies. The current profile is work/shared-engine/compile-20261202T220600267593Z, with unchanged independent lookup and word-output proofs.

`tools/probe_visibility_capacity.py` executes the original pinned OMF code under optional Unicorn 2.1.4 with normal LE relocation and flat, explicitly initialized map data. It patches no function and invokes no gameplay or DOSBox game smoke. Native controls with 2/512 sectors return1 within the list; a 513-sector/2052-wall corridor returns1 after a two-byte write of512 at worklist index512 mutates colnext[0] low16. Both releases reproduce the same event and preserve their ABI. Independent tests check ring closure, reciprocal portals and intersection parameter bounds. The evidence is a local native-function counterexample within declared count limits, not an assertion about shipped maps or complete game loading.

Install the optional research dependency under ignored scratch, then reproduce:

```text
python -m pip install --target work/analysis-deps unicorn==2.1.4
python tools/probe_visibility_capacity.py --dependencies work/analysis-deps --output work/visibility-capacity/result.json
```

[The capacity record](SHARED-ENGINE-CAPACITY.json) pins the driver and native library identities. The returning overflow must be preserved through a faithful representation; a new cap or silently widened worklist is not accepted. Whole-engine registration remains open with zero credit. Full regression acceptance passes84 tests and both fixed production identities; the ordinary production/test path does not need the optional emulator.
