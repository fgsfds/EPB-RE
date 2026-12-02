# Exact C restoration workflow

This setup adapts Fate-RE's compiler provenance, bounded diagnostics and exact acceptance approach to EPB. The original production build remains `python tools/build_epb.py`; it now compiles any registered C sections before constructing both executables. Python 3.10+ is required. Bundled compiler experiments use Windows and the pinned Watcom 10.5 compiler, W32RUN, DOSBox Staging 0.83.1 and its dependencies listed in `tools/inputs.sha256`. DOSBox runs with dummy video/audio and no console. No game assets or gameplay smoke are needed.

The Watcom startup object's provenance is known; the original compiler for every game object is not. Do not treat the bundled compiler as an established match for all game code. NASM 3.02 and existing EPB OMF/LE helpers are retained. Fate-specific addresses, routines, binders, fixtures and coverage tables are not portable.

## Commands

```powershell
python tools/restore.py context game_setup_helpers
python tools/restore.py compile --build work/probe
python tools/restore.py probe <registered-unit> --build work/probe
python tools/restore.py validate --build work/restoration-build
python tools/restore.py validate --full --build work/restoration-build
python tools/restore.py doctor --build work/restoration-build
```

`context` prints matching runtime sections with counts and at most eight binding/relocation samples per target; add `--details` for complete evidence. `compile` builds registered units; `probe` compares one registered object's placed section against the current assembly baseline, including LE relocation tuples. `validate` rebuilds both production images and checks the fixed sizes and SHA-256 values in `tools/inputs/versions.json`. A passing report records source/tool and output hashes; input mutation during validation fails. `doctor` checks that evidence against current inputs and outputs. Full validation additionally runs tooling tests. There are no Fate behavioral fixture or game smoke commands in this port.

## Registering a section

`tools/data/restoration-units.json` registers restored sections. Each entry has `source` (relative to `src/`, without `.c`), a unique lowercase DOS `name` of at most eight characters, optional `flags` (default `/4r /s /or /bt=dos`), and explicit `targets` placements. For example, the structure is:

```json
{
  "source": "game/candidate",
  "name": "cand",
  "flags": "/4r /s /or /bt=dos",
  "targets": {
    "retail-1.0": {
      "source": "existing_runtime_source",
      "section": 1,
      "bindings": {"external_symbol_": [1, 1234]}
    },
    "update": {
      "source": "existing_runtime_source",
      "section": 1,
      "bindings": {"external_symbol_": [1, 5678]}
    }
  }
}
```

This is a schema example, not valid EPB bindings. Derive real bindings and OMF section indices from evidence. Include `address` in a placement when a source filename appears more than once in that target; ambiguous matches fail. Placement inherits size/address/object from that target's existing `runtime-layout.json` row. C replaces the complete runtime source section in the production build; each target may use a different unit if needed. Unregistered sections continue through NASM. Keep the assembly oracle for focused probes until an independent oracle exists. Whole-image acceptance always checks both versions, even if only one has a C placement.

Production C binding checks both global PUBDEF and private LPUBDEF entry addresses against any registered own-symbol bindings. Local entries are opt-in for compiled C; ordinary historical-object public enumeration is unchanged.

For C literals in a historical unit, add `"data_sections": [{"section": 2, "omf_section": 2}]` to the placement using independently verified section indices. Original DATA remains in the executable; compiled and original non-relocated DATA must match in bytes, length, class and name, and the `@segment:<name>` binding must equal the original CODE binding. Referenced owned DATA symbols must also bind to that base plus their compiled entry offset. The pinned original module is carried into both focused and production binding. CODE references to owned nonempty DATA/BSS, through either section or local-symbol fixups, require this proof. Relocated DATA is unsupported. Explicit BSS mappings use the additional ownership gate below. A C-only literal change is rejected even when its CODE is unchanged. Literal bytes receive no C instruction credit.

For owned zero storage in a historical unit, add `"bss_sections": [{"section": 5, "omf_section": 5}]` with independently verified indices. DATA and BSS mappings cannot reuse either side's section index. Original and compiled classes/names, nonempty zero extents and complete public/private definition inventories must match; relocations in BSS and ambiguous segment/definition names fail. The native loader includes LPUBDEF entries whenever BSS ownership is requested. This is opt-in; ordinary historical linkage keeps its global-only entry table.

The BSS base must be independently established by original segment bindings and/or original symbol bindings minus their pinned definition offsets. Every available proof must agree. The compiled `@segment:<name>` binding must equal that base, and every supplied owned-symbol binding must equal base plus its original/compiled offset. A native bound symbol cannot disappear from the compiled bindings. The complete extent must fit the original LE virtual object and lie wholly after its file-backed pages. Mapping zero bytes inside file-backed pages is deliberately unsupported. No storage or file bytes are added or overwritten, and BSS receives no instruction credit. This placement proof does not establish C-level array bounds, pointer arithmetic or type/ABI safety.

Known error continuations belong to qualification. A failure handler that may return must not be declared noreturn or excluded merely to make later C accesses defined. Preserve any native operation that cannot yet be expressed with defined source semantics at an explicitly audited foreign boundary, and count its actual instructions as assembly.

The port supports complete runtime sections and complete pinned historical CODE sections. Historical placement and instruction attribution are described in [the OMF restoration audit](OMF-C-RESTORATION.md). Arbitrary leaf splitting, startup overlays, switch-group binders and behavioral fixtures remain unsupported; do not infer those Fate features from whole-section support.

## Compiler evidence and caches

The driver in `tools/restoration_build.py` is adapted from Fate-RE. Use a named build directory directly under ignored `work/`. Source files are staged under their DOS object alias; headers are flattened by basename, with conflicts rejected. Resolve includes conservatively across preprocessor branches; computed or unresolved includes fail. Use ASCII DOS-compatible header names.

Cache keys include transitive source/header hashes, flags, compiler/runner/DOSBox identities, driver hash, command and timezone. Cached object and log hashes are checked. Pending provenance is invalidated before compilation and previous outputs removed. Failed compiles cannot inherit an earlier success. Stage/source stability and freshness checks guard production placement. Historical OMF timestamps can vary; compare linked bytes/fixups rather than assuming object hashes must be stable across clean builds.

Keep `work/<batch>` logs and candidate variants. Record only useful unresolved clues in `C-RESTORATION-ATTEMPTS.md`. Coverage reports must distinguish fresh C, historical objects, handwritten assembly, inline instructions and tables; this setup establishes no C coverage claim.

## Tool provenance

Compiler driver, recovery helper, diagnostics and bundled DOSBox/Watcom inputs were taken from the local Fate-RE restoration checkout at `c89786694055b284ea2d57598e44ebbc02cb3bf9` and adapted for EPB. Original input hashes and DOSBox GPL license are retained. `recover_watcom105.py` can reconstruct the pinned compiler from separately supplied verified Watcom 10.5 media and Open Watcom decoder sources; these media are not required for normal builds. Recovery uses upstream-attributed generated decoder source in ignored scratch.

## Matched compiler idioms

- The two map-tile family switches match `/4r /s /ot /bt=dos`. Size optimization (`/os`) creates sparse dispatch tables instead of the original comparison trees. Keep their 10-byte and 2-byte alignment spans in assembly; they earn no C credit.
- Register-only `#pragma aux` identities with truthful input/output and clobber contracts can select callback-address registers without handwritten instructions. For CRT initialization, the actual call-site contract preserves ECX while allowing EAX/EDX scratch. Declaring an unnecessarily narrow initializer clobber set added an incorrect EDX save/restore.
- A byte-to-full-register promotion is not interchangeable with an explicit full-register mask for exact matching. In the decimal-parser probe, MOVZX versus AND is a real instruction mismatch. Preserve defined upper-bit semantics rather than inventing a register getter with unsupported high bits.

- Retail sprite-trigger dispatch requires a common post-switch success return with `/4r /s /ot /bt=dos`; early `return 1` cases duplicate the success sequence (90 bytes versus 84). The update variant matches size optimization (`/os`). Preserve each version's distinct control flow and retain trailing alignment as assembly.

- The retail sprite-handler operand `0x1b0` is a relocated data pointer to the original `...` string, not an integer ID. Model it as an external data symbol. Identical instruction bytes without that OMF fixup fail the LE gate.

- The CRT output callback accepts a full-width character argument even though it stores one byte. An `unsigned char` parameter emitted `mov bl,dl`; the pinned CRT uses `mov ebx,edx`. Keep the actual argument width and truncate only at the byte store.
- The primary formatter sets the callback register before preparing the argument-slot and format registers. Its caller-stack variadic cursor uses the pinned Watcom ABI; changes to that setup require complete code and LE verification.
- Exit registration publishes its callback entry before the count. Volatile access declarations retain that observable store order; a reordered pair has equal size but fails byte verification. The dispatcher is separately qualified as described below.
- Sound-owner records are 16 bytes in retail and 44 bytes in the update, with the owner at offset zero. The C type has a compile-time width check. Each lookup is 52/50 instruction bytes; all 12/14 alignment bytes remain assembly.

- The pointer-based sprite classifier returns a byte in AL; the scalar-picture classifier returns a full int in EAX. The pointer version uses a defined EAX-to-AL conversion for true and an AH flag byte, plus an explicitly sign-extended EDX index. These are register-only ABI declarations, not handwritten instructions.
- A register getter does not reserve its register against ordinary C temporaries. Check the entire generated context and every live value. In the sound-scan research, a local owner overwrote the counter; hiding the owner then let a flag load overwrite it. Neither candidate qualifies despite close byte counts.
- The exit dispatcher has only initialized EBX count, EDX byte offset and EAX callback states plus a volatile callback slot on the stack. Its complete 59-byte code and three LE sites qualify in both releases; it sets the reentrancy sentinel before invoking callbacks in reverse order.

- Watcom port intrinsics reproduce the byte and word access wrappers with `/4r /s /or /bt=dos`: `inp`/`outp` and `inpw`/`outpw` preserve access width without authored instructions. Keep the final byte-wrapper zero as data outside the C span. The `_disable` intrinsic matches CLI/RET, while `_enable` adds CLD and does not qualify.
- The stack-availability query captures initialized ESP through a register-only declaration and transfers it to EAX before reading the volatile CRT boundary. This produces the native direct memory subtraction (9 bytes, one LE site); allowing the load first saves EDX and emits 13 bytes. The qualified helper has no local frame or stack adjustment before the capture.

- The floating formatter's 95-byte fraction trimmer needs the original full-word mask condition, not an extra TEST after a promotion identity. A union initialized from the format pointer, with only its low byte updated, makes all bits defined. Masking the full word and retaining its initialized result through a register-only EDX identity selects the exact AND/branch. Direct byte conditions emitted 92/97/98-byte alternatives. Keep the native numeric-string precondition: trimming may inspect the character before the exponent/end marker.
- The 16-byte exchange helper after CRT region initialization operates on a heap-allocation control word, not a callback. The concrete consumers in `segmented_runtime` test this word before acquiring heap regions; no indirect call through it exists in those paths. Use an unsigned value and preserve EDX through the function's `modify exact [eax]` contract. Both LE data sites must match.

- Exponent formatting matches a 169-byte group containing the 6-byte control-word setter and a complete 163-byte writer. Its signed magnitude negation and width-plus-one use explicit unsigned wrapping before conversion to the pinned 32-bit signed representation. Capture the initialized incoming EBX width only after the output pointer/magnitude and volatile capacity are staged; no EBX write precedes that capture in the qualified object. A register getter does not independently reserve EBX. The caller passes a real width value in that register.
- Keep the exponent divide numerator in EAX before assigning EBX=10, increment the output pointer before copying the quotient back to EBX, and retain the native POP ESI/RET at group +167. The still-native fixed writer branches to that epilogue. Its retained assembly must use the original +169 origin and explicit +6/+167 entry aliases after splitting the prefix; the full PART=0 oracle remains unchanged.

- The frame-rate display matches 137 bytes and ten LE data sites under `/4r /s /ot /bt=dos`. Its sample ring has 16 entries, the numerator is 1920, elapsed subtraction and ring-index addition explicitly wrap at 32 bits, and equal ticks skip division/drawing. Keep the seven intervening alignment instructions in assembly.
- Select the initialized sample in EDX before comparison and subtraction; no intervening EDX write is permitted. A C local extended across ABI helpers instead adds an ECX copy. Capture the ring's byte offset in EAX, using an aligned int access within the complete array object. Complete object and whole-image comparisons validate these register lifetimes.
- The opaque engine object identifies the target as `printext256_`. Its body consumes CX for the background color and a stack byte for font size; EAX/EBX/EDX are scratch while ECX is unchanged through its shared exit. The C adapter describes promoted 32-bit parameter words. Staging -21 in ECX and 31 in EBX gives fully initialized, sign-extended values; full-word getters return ints. Short getters in CX/BX add MOVSX; declaring a short return in ECX/EBX is rejected by Watcom, and narrow parameter registers spill these promoted arguments to the stack. The original C prototype is not inferred solely from this adapter. Preserve the audited complete call sequence and actual argument values.

- The clock/flush group matches 21 bytes under `/4r /s /or /bt=dos`: a tail thunk to the pinned `__clock_` plus a NULL-stream dispatcher to `__flush_`/`flushall_`. The actual clock object returns a full unsigned tick word and saves EBX/ECX/EDX. For NULL, discard flushall's result and return zero; non-NULL branches directly to the per-stream flush. The preceding zero byte remains data outside the C unit. Retain the group's +1 origin for both relative targets.
- Never assign an ordinary C scalar in one call argument and read it in another argument of that same call. Pinned argument evaluation order does not make that scalar expression defined C. When a legacy ABI genuinely communicates initialized register state, audit the selector/getter order and preservation in the complete object; do not turn arbitrary caller registers into fictional initialized C inputs. The unresolved diagnostic probes receive no credit.

- Whole historical CODE replacement is keyed by original SHA-256, original section and exact target address; the generated C section remains a separate field. The pinned module is still hash-checked and retained as the independent probe oracle. `context <unit>` shows its native OMF identity, and `probe <unit>` compares complete bound bytes and relocation tuples. Complete build routing is regression-tested with a C-payload mutation that must fail the output hash gate.
- Historical CODE attribution requires reviewed `[offset, length]` instruction ranges. Gaps are data/padding; malformed, overlapping or out-of-bounds ranges fail. Inline detection follows transitive C dependencies. Unaudited mixed sections remain entirely assembly risk; historical CODE can use the pinned manual inline audit described below. Unregistered CODE/startup remains opaque. See `c_from_omf` in the inventory; it is a subset of `c`, not an additional byte category.
- ASCII lower/upper, random generation, descriptor position, rewind and error strings match `/4r /s /or /bt=dos` as complete historical sections. The standard-stream selector needs explicit defined shifts/adds for its 26-byte record stride: direct multiplication emits IMUL and 17 bytes instead of the original 31, under both `/or` and `/ot`. Its initialized EDX original and EAX offset identities emit no authored instructions.

- The second historical I/O batch qualifies eight complete sections (527 bytes per release). Prefer the real partial-write retry loop in EPB's 217-byte `__flush_`, rather than copying Fate's different flush algorithm. Use unsigned address arithmetic for transient cursor decrements after failure and wrapping unsigned arithmetic for buffered-count/seek updates. Read the initialized EBX buffer into EDI only after the NULL guard, and load EAX's reset buffer before clearing the count.
- `crtstrm.h` models only the 20-byte field prefix and 8-byte stream links. The actual CRT record stride remains 26 bytes and must not be inferred from sizeof(Stream). All new sections' instruction ranges cover their complete CODE; original data, the DOS terminal syscall body and other unconverted sections remain original inputs.

### Processor mode is a per-section hypothesis

The complete random utility qualifies with `/5r /s /ot /or /bt=dos /mf /r`: Pentium mode selects its original XOR/byte-load scheduling and four-byte routine alignment. The same candidate under386 mode selects MOVZX and under486 speed mode aligns entries to16. Preserve evidence before changing flags; do not generalize one module's match to all game/CRT objects. The mode does not resolve the existing fwrite divide-high scheduling or allocfp partial-word prefix mismatches. Alignment bytes reproduced by the compiler remain padding, excluded through audited `[offset,length]` instruction metadata.

For this game utility, flat memory model `/mf` also recovers original OMF group-frame identities `(1,2)`; `/ms` happened to produce identical final bound bytes with target frames `(5,None)`. Compare normalized original/generated OMF relocation forms and frames as well as the final byte/LE gate when qualifying a new compiler mode. Existing runtime sections keep their independently qualified modes.

### Source bounds and compiler-widened loads

The frexp probes demonstrate that a correct unsigned-short union access can compile into a DWORD stack load followed by masks. Ordinary double nonzero comparison also compiles into integer high/low signed-zero tests. Audit C-level object accesses and the compiler's complete emitted context before inferring a source overread from machine operand width. Continue proving the full source-level ranges supplied to memcpy/memcmp and other library operations. The frexp candidate remains unregistered until its entire section matches.

Caller searches must cover both virtual addresses used by relative-call assembly operands and object-relative values used in relocated pointers. Retain the exact original module/section and classify each matching binding, rather than treating one numeric address convention as exhaustive.

## CODE-based constants in Watcom 10.5

A declaration with `__based(__segname("_CODE"))` uses the compiler's current-code pseudo-segment. A formatter probe places its declared alphabet before the first routine in the same `_TEXT` CODE section and uses CS addressing, reproducing the original layout. The literal name `_TEXT` is different: it creates another CODE segment and can add ES selection. A tested const_seg pragma did not provide the desired placement in this compiler. Preserve whole-section checks and classify constant bytes as data; correct placement alone gives no instruction credit. The integer formatter still fails its complete code probe; see the unresolved attempt. This syntax is also present in the pinned original compiler's WIN headers (BASED_CODE in AFXVER_.H and INITGUID.H).


Watcom `/of+` forces an EBP frame even when an optimized leaf would otherwise omit it; `/of` alone does not guarantee that frame. The production manifest accepts the exact `/of+` option, retaining rejection of command operators and redirects. The complete GUS error dispatcher qualifies with `/5r /s /of+ /ot /or /bt=dos /mf /r`; this does not qualify the separate detection wrapper or establish flags for all GUS objects. Named static literal arrays can use `#pragma data_seg("CONST","DATA")`, provided the existing `data_sections` ownership gate proves the compiled/original CONST identity and all bindings. The message dispatcher demonstrates this with compiled section 6 mapped to original section 2. Full-image bytes and LE verification remain required.


A pinned original CODE section may reference its own initialized DATA only through named globals, without an @segment binding. The data gate can independently derive the original DATA base from each bound native public's address minus its native section offset. Every such proof and any existing segment proof must agree; ambiguous/missing/invalid proofs fail closed. Exact bytes, name, class, lack of DATA relocations and compiled owned-symbol offsets remain mandatory. The MPU module exercises this path for its two initialized globals. Its `/ol` loop-optimization setting is also necessary to recover the original polling-loop and initialization layout; it does not establish flags for unrelated modules.

## Audited authored assembly in historical C

Whole-section byte/LE acceptance remains mandatory. An optional placement `inline_assembly` audit can distinguish reviewed authored instructions from compiler C inside complete historical CODE. Runtime-source replacements retain the conservative whole-section policy. This is a manual instruction/site audit, not automatic assembly provenance inference.

The descriptor has exactly four fields: `sources` maps every transitive source/header path to its SHA-256 after CRLF-to-LF normalization; `declarations` maps `path:aux_name` to the hash returned by `tools/inline_audit.py` after comment removal/newline normalization; `code_sha256` pins the complete unbound compiled CODE; `ranges` lists ordered `{offset, bytes, declaration}` records. `bytes` contains the exact raw instruction hex including whole relocation operands. Review all declarations, source calls, compiler copies, instruction boundaries and original fixup identities before generating pins. The DPMI registration is the first concrete example.

Production binding rechecks source/declaration inventories and full CODE identity. Audited ranges must be nonempty, nonoverlapping, within reviewed instruction ranges, byte-exact, and must not cut a relocation operand. Every authored declaration must have a mapped range and every range must name a known declaration. Only literal-instruction aux declarations are supported; raw asm blocks, numeric opcodes, computed/macro instruction bodies and duplicate declarations reject audited credit. Changed source, headers, declarations or compiler code require fresh manual review and pins. CRLF/LF checkout differences alone are accepted; other source edits are not normalized away.

Coverage independently revalidates these pins against the selected fresh build. Valid ranges become `authored_inline_assembly`; remaining reviewed instruction bytes become `c`, and omitted padding stays data. Missing audits keep the entire mixed instruction span in `inline_or_mixed_upper_bound`. These are disjoint counters. Source-assembly totals and percentages include standalone assembly plus both inline categories; `c_from_omf` counts only the C subset. The full regression gate tests stale/missing/extra sources, changed or unsupported declarations, changed compiler bytes, range overlaps/padding/relocation cuts, production enforcement and alternate build paths. Hashes freeze reviewed evidence; they do not prove a reviewer found every authored site or selected correct instruction boundaries.

### Audited private secondary outputs

The qwrite restoration demonstrates a narrowly scoped register-only output read when an original hardware primitive has more initialized outputs than its scalar C return. This is not permission to assume arbitrary incoming registers. Prove all reaching producers initialize every consumed bit, independently audit every intervening instruction and callee clobber on every path, and verify errors/early returns bypass any uninitialized read. Freeze that source and complete compiled section; re-audit after any change. In qwrite, EAX is the mode-query or append-seek output, and EDX is explicitly assigned the write result then preserved by the optional errno setter. Full path details are in the OMF audit. Do not replace these proofs with unused operands, false clobbers, hidden result buffers or a compiler-accepted aggregate pragma: the tested eight-byte aggregate still reads unwritten storage.

### Explicit paired FLAGS stack effects

The gusrec entry/exit primitives demonstrate the existing native 16-bit PUSHF/CLI/POPF context with truthful ESP clobbers. The entry changes ESP by -2, the exit by +2; both spans remain authored assembly. Qualify only with a fixed valid frame, fully derived stack effects, balanced child calls, no unsafe SP-relative C access or invented output storage, and proof that every normal path restores the exact saved word before its epilogue. The accepted recording routine uses register-only arguments and no C stack operands inside the interval. Its source/code/site/fixup pins freeze that proof. Do not omit ESP from the contract, assume arbitrary compiler-generated stack accesses are safe while biased, or generalize the result to different cleanup/exception paths without a fresh audit.

## Legacy pragma detection and research line metadata

Inline-risk detection recognizes native continued pragmas and bodies ending at newline/EOF without a semicolon. Such syntax stays conservatively assembly risk; it does not gain a production audit merely by being detected. `inline_assembly` still requires its supported literal syntax, complete declaration/range mapping and all existing byte/fixup gates. An unmapped legacy body cannot silently count as pure C. Registered unit classifications are unchanged by this detector correction.

For shared-engine research, `qualify_shared_engine.py --defined-arithmetic --line-info` adds native `/d1`, compares the same complete sections/definitions/fixups and both placements, and retains validated LINNUM records. `audit_shared_engine.py --line-object <matched-engine.obj>` can associate direct aux uses with candidate native line offsets. This is diagnostic only: native line spans can include C setup, calls may lack a line record, and `/d1` does not identify included-header function lines. Neither missing uses nor metadata candidates prove emission or instruction boundaries. Partial manual ledgers, such as `docs/SHARED-ENGINE-SITES.json`, are not accepted production audit descriptors and assign no C or authored-byte credit.

## Compiler word-output research profile

`qualify_shared_engine.py --defined-arithmetic --word-output-intrinsic --line-info --preprocess` routes the engine's 15 `koutpw` calls through the pinned `outpw` compiler intrinsic. The macro evaluates each argument once and retains the native low 16-bit port/data words. The former authored body is removed; an unused ABI-only declaration remains, with no fake empty implementation. Every current result is discarded. The full engine, DATA/BSS definitions and both bound placements still pass all original gates. This remains an opt-in research profile, with no production registration or C credit.

The qualifier retains all six untouched upstream source/license blobs under `seed/`, pins every original and adapted input, and reconstructs the staged profile before acceptance. `--preprocess` uses the same `engine.c` through a separate compiler output alias (`engpp.obj`, native text, not OMF), preserving the real source filename without overwriting `engine.obj`. Source reconstruction, the qualified preprocessor output hash, identical staged source/header/tool maps and compiler flags are checked before line-map association. A preprocessor map from the old macro headers is rejected for a new profile. Native DOS output-name case differences are accepted only with the exact output hash.
