# Historical OMF sections restored in C

The production linker can replace a complete pinned CODE section with a freshly compiled C section. Original OMF files, their input hashes and all other sections remain unchanged. Both EPB releases must still pass the pinned whole-file sizes and SHA-256 values, including LE relocation serialization. This is whole-section support; partial instruction splicing, startup replacement and arbitrary private compiler contexts are not implemented.

## First audited sections

| C unit | Pinned original input | Original section | C instruction bytes per release |
| --- | --- | ---: | ---: |
| `crtlower` | `tolower-3f4f60317b91.obj` | 1 | 14 |
| `crtupper` | `toupper-7d957d7e7888.obj` | 1 | 14 |
| `crtrand` | `rand-882885d22982.obj` | 1 | 58 |
| `crttell` | `tell-37eb63b7bf19.obj` | 1 | 17 |
| `crtrewnd` | `rewind-f3c5a99de0ef.obj` | 1 | 23 |
| `crterr` | `strerror-5d949b082315.obj` | 1 | 23 |
| `crtstd` | `iobaddr-1e7afff888d4.obj` | 1 | 31 |
| `rterrno` | `seterrno-62c116b234df.obj` | 1 | 52 |
| `rtflall` | `flushall-4e9980965f46.obj` | 1 | 52 |
| `rtvprint` | `vprintf-b404698a136b.obj` | 1 | 17 |
| `rtprint` | `printf-bcdf9d665ee7.obj` | 1 | 34 |
| `rtputs` | `puts-9273bff13f9f.obj` | 1 | 45 |
| `rtflen` | `filelen-9abab34067e0.obj` | 1 | 61 |
| `rttty` | `chktty-a32e400a31bd.obj` | 1 | 49 |
| `rtflush` | `flush-e775f4475762.obj` | 1 | 217 |
| `rtputch` | `fputc-839d955764ee.obj` | 1 | 164 |
| `rtmode` | `iomode-05ed89b2a986.obj` | 1 | 106 |
| `rtchr` | `strchr-021d9a384dfe.obj` | 1 | 20 |
| `rtncopy` | `strncpy-40ca550a0360.obj` | 1 | 37 |
| `rtncmp` | `strncmp-aead01a2092f.obj` | 1 | 41 |
| `rtbits` | `bits-3fad691169ae.obj` | 1 | 62 |
| `rtpbrk` | `strpbrk-d6370a73d2bb.obj` | 1 | 74 |
| `rtdiv` | `div-264ccbc9963a.obj` | 1 | 56 |
| `rtenv` | `getenv-a7ed7299069d.obj` | 1 | 97 |
| `rtstrlen` | `strlen-2b8c6e134c13.obj` | 1 | 25 |
| `rtconcat` | `strcat-415da8c23c09.obj` | 1 | 51 |
| `rtmemcpy` | `memcpy-e49af20323f2.obj` | 1 | 37 |
| `rtsscan` | `sscanf-2de0d81f96d5.obj` | 1 | 117 |
| `rtfscan` | `fscanf-9adcd2483abd.obj` | 1 | 164 |
| `rtfarcpy` | `fmemcpy-dddcdfc0a1a6.obj` | 1 | 40 |
| `rtioexit` | `ioexit-c31e11a6c465.obj` | 1 | 105 |
| `rtseek` | `fseek-93a943ad72f4.obj` | 1 | 318 |
| `rtclose` | `fclose-561edf828244.obj` | 1 | 323 |
| `rtgetc` | `fgetc-685077049ecb.obj` | 1 | 356 |
| `rtformat` | `fprtf-8de73aae0a2d.obj` | 1 | 144 |
| `rtfread` | `fread-2174fac7e464.obj` | 1 | 475 |
| `rtfputs` | `fputs-abcd092a24e4.obj` | 1 | 123 |
| `rtfloat` | `noefgfmt-69d6300a0eec.obj` | 1 | 18 |
| `rtfatal` | `xmsg-b654611006f1.obj` | 1 | 34 |
| `rtexit` | `exit-b692502e7ea2.obj` | 1 | 47 |
| `rtstol` | `strtol-2b1f34ae946b.obj` | 1 | 467 |
| `rtnan` | `nan_inf-2131097bd974.obj` | 1 | 146 |
| `rtcnvs2d` | `cnvs2d-d0e325837432.obj` | 1 | 14 |
| `random` | `random.c-6153148cbd43.obj` | 1 | 220 |
| `rtfloor` | `floor-408db2d2d240.obj` | 1 | 60 |
| `rtmerr` | `_matherr-0e7fa19a1405.obj` | 1 | 125 |
| `rtmath2e` | `math2err-07aee6600ac2.obj` | 1 | 229 |
| `rtmath87` | `math87e-84bd1a4aec92.obj` | 1 | 123 |
| `rtpowerr` | `pow87e-c3e1e8a0b47f.obj` | 1 | 137 |
| `rtlogerr` | `log87e-7909a6cd3ee0.obj` | 1 | 60 |

These fifty sections contain 5,322 instruction bytes per release and 88 complete routines, including the private random-seed address helper and the shared error/flush entry groups. Complete native and generated CODE was inspected: every byte in these audited ranges is an instruction; the random utility excludes seven compiler alignment bytes, and the other forty-nine sections have no embedded tables or alignment gaps. Their range is `[0, section_size]`; random uses the explicit offset/length pairs below. The error messages and error-pointer table remain original DATA/CONST sections and receive no C credit. Aliased lowercase/uppercase public entries retain their original placed addresses.

Each candidate passed complete byte and LE probes for both target bindings. The production path uses the new C payload, rather than merely recompiling it for a comparison; regression tests explicitly distinguish C from original bytes and reject a mutated C payload through the complete build hash gate. The current tooling passes all 32 regression tests at its full acceptance gate, including private-entry binding checks; source-only batches also require all complete-section probes and both whole-executable gates.

## Registration

A target placement has this shape (schema example, not EPB values):

```json
{
  "omf": {"sha256": "<pinned 64-character SHA-256>", "section": 1},
  "address": 65536,
  "section": 1,
  "bindings": {"external_symbol_": [3, 1234]},
  "instruction_ranges": [[0, 14]]
}
```

`omf.section` selects the original object section. The outer `section` selects the compiled C section. The original hash, section and address must identify exactly one placement in that release's pinned OMF manifest. Original and replacement must be CODE; size must match completely. Duplicate placements, invalid identities and ambiguous selections fail. Symbols and LE object-relative targets are derived independently from the original object and manifest; do not copy Fate addresses.

Run `python tools/restore.py context <C-unit> --details`, `probe <C-unit>` and the normal `validate` gate. Tooling changes require `validate --full`. Probes compare all linked bytes and full relocation tuples to the hash-checked original section. The original oracle remains required even when C is registered.

## Attribution and provenance

Instruction ranges are explicit reviewed metadata, not an inference from the historical CODE class. They must be ordered, nonoverlapping, nonempty and within the whole section. Gaps are classified as data/padding. If the C source or a transitive header contains authored inline instructions, all audited instruction bytes remain assembly risk; this feature does not introduce inline-range exceptions. Remaining historical CODE and startup objects stay opaque. `c_from_omf` is included in `c` and must not be added a second time.

The first C idioms were compared with local Fate-RE `src/runtime/ascii_lowercase.c` and `src/runtime/random.c`, observed at checkout `c40590afc82baee7423c626e885e90a222ac2fbd`, then independently qualified against EPB objects. The other C routines follow their complete pinned EPB instruction/data contracts. Scratch source/flag-hash variants, compiler objects/logs/provenance and both releases' bound payloads remain under ignored `work/omf-crt/`. The original EPB compiler version remains unproven for other modules.

## Additional I/O section contracts

The second batch adds eight sections and 527 instruction bytes per release, all compiled with `/4r /s /or /bt=dos`. The error setters share their body; flushall counts matching stream records and flushes pending output. The vprintf/printf adapters preserve the original Watcom stack argument cursor. Puts returns the second character-call result on failure and uses defined wrapping for count-plus-one. Filelength restores the previous descriptor position even when the end-position seek fails, then returns the saved end result. Terminal flags use initialized BL/CL byte identities.

The 217-byte per-stream flush body retries partial writes. Its cursor is an unsigned 32-bit address, so updating it by a failed-write result does not form an invalid C pointer before the loop exits. Remaining-byte and negative-seek arithmetic also wrap explicitly. The input buffer is initialized in EBX, tested for NULL, then read unchanged into EDI only on the successful branch. Reset loads the buffer into EAX before clearing the buffered count. Plain C first emitted 215 bytes, then an early EDI handoff emitted a differently ordered 217; the final complete body and all relocations match both releases. No authored inline instructions are needed.

`crtstrm.h` is explicitly a 20-byte prefix view; it is not the original 26-byte record stride. Its prefix and 8-byte link widths are compile-time checked. These routines dereference links and fields but do not step by sizeof(Stream). The standard-stream selector retains its separate 26-byte record view.

EPB's flush loop differs from the earlier Fate flush implementation, so it was reconstructed from the pinned EPB section. Fate's `errno.c` and stream-layout header were consulted as idiom references; the complete EPB objects and bindings remain the qualification authority. Full source/object/log/provenance/header variants are archived under ignored `work/omf-io/`.

## Buffered output and descriptor modes

The third batch adds the complete 164-byte `fputc` section and 106-byte descriptor-mode query/setter section (three routine bodies per image). All bytes in both ranges were inspected as instructions; no inline assembly, embedded data or padding is counted as C. Both exact production objects pass independent original-object probes; rtputch has no LE sites, rtmode has five per release.

`rtputch` checks write permission, reports errno 4 and sets the stream error flag on failure, allocates a missing buffer through the original helper, inserts a carriage return before a text-mode newline, flushes on capacity/buffering conditions and returns the unsigned character or -1. Its ordinary C matches the pinned complete section directly. `crtfile.h` extends the existing 20-byte prefix with the capacity and two tail bytes (fallback character and temporary-file tag); compile-time sizes are 20/26. The prefix view remains unchanged for previous units. Call contracts preserve the observed caller registers; allocation/flush/error routines themselves remain separately bound inputs or accepted C replacements.

`rtmode` bounds-checks descriptor queries using unsigned comparison, retains the original signed comparison with 5, lazily marks/checks terminal state for the initial descriptors and reloads the mode table after the terminal call. The setter marks bit0x4000 and uses an explicitly unsigned four-byte offset. Initialized register-only EAX/EBX/EDX and CL/CH identities preserve allocation and address calculation; they contain no authored instructions. Two pure-C query variants first selected the wrong byte/address registers; the final query matches85 bytes. Explicit setter offset lifetimes then reproduce the remaining21 bytes. Complete evidence is under ignored `work/omf-buffer/variants/`.

## String search, bounded copy/comparison and character sets

The fourth batch restores five complete sections: strchr 20, strncpy 37, strncmp 41, the character-set builder 62 and strpbrk 74 bytes per image. Every byte in these ranges is an instruction. The eight mask bytes remain original DATA and receive no C credit. Both actual production C objects and original OMF CODE sections are independently bound and compared in both releases; the builder and set-search each have one LE data site. Whole production builds preserve both pinned files including LE serialization.

Character search converts its int argument to an unsigned byte, returns the terminator when searching for zero and returns NULL when the byte is absent. Bounded copy preserves its initial bottom-test jump, copies until zero/count exhaustion, pads the remainder and returns the original destination. Its explicit C labels reproduce the original layout without authored instructions. Bounded comparison uses unsigned characters and retains the observed second memory read of the left byte through a volatile char view; initialized CL/CH identities select the original byte halves, and EBX/EAX identities preserve the integer difference. Zero count returns before any read.

The builder clears exactly 32 bytes, then sets one table-selected bit for each nonzero unsigned input byte. The search builds that local set and returns the first matching source byte. Promoted indexes are nonnegative and in 0..31/0..7; arithmetic right shifts are defined because operands are nonnegative. The EAX index identity after the builder's shift preserves the native SAR/AND order. Explicit EDX set lookup and EAX mask lookup lifetimes preserve search's register use and early return epilogue. All auxiliaries consume initialized values and emit no authored instructions. Source/flag-hash variants, objects, logs, provenance and complete bound payloads are retained under ignored `work/omf-strings/`.

## Compiler-generated segment handling and CRT intrinsics

The fifth batch restores five sections, totaling 266 instruction bytes per image: division 56, getenv 97, strlen 25, strcat 51 and memcpy 37. All bytes are instructions, with no inline opcode pragmas or embedded tables. Production flags are `/4r /s /or /bt=dos /ms /r`. The pinned compiler's own embedded usage describes `/ms` as the small memory model and `/r` as saving/restoring segment registers. Default flat code omitted ES setup; small-model code recovered setup, and `/r` recovered the remaining ES push/pop in the struct-return division body. This establishes flags that reproduce these sections, not the compiler identity of every game module.

Division computes quotient and remainder on the standard C div domain: a nonzero denominator and representable signed quotient. The compiler emits both original signed divisions, the eight-byte result copy and exact hidden return/ES preservation. The source does not claim portable defined semantics for invalid division inputs. Environment lookup handles NULL environment/name, finds a case-insensitive matching prefix followed by '=', and returns the value. A successful bounded comparison establishes that the indexed delimiter byte exists. The initial bottom-check jump and initialized ECX entry reproduce its native loop; the global environment pointer contributes one LE site per image.

The three string/memory wrappers use Watcom's `#pragma intrinsic`, which asks the compiler to generate the operation. They contain no handwritten instructions and retain the compiler-generated segment handling. Standard strlen, strcat and memcpy preconditions apply, including valid terminated strings, adequate output space and nonoverlapping copy ranges. All five actual production objects pass complete original-object byte/LE probes and both whole-executable gates. Evidence is retained under ignored `work/omf-misc/variants/`. The unsupported guessed `/zef` option and failed help-option attempt receive no acceptance or coverage credit.

## Formatted-input adapters and callbacks

The sixth batch restores complete sscanf/vsscanf and fscanf/vfscanf sections, including both private callbacks in each object: 117 and 164 instruction bytes per release, eight routine bodies in total. All bytes in both audited ranges are instructions; there are no tables or inline opcode pragmas. Each section has two LE callback-pointer sites per image. All original and compiled public/callback offsets, complete bound bytes and LE tuples match. The actual production C objects also pass both complete executable gates.

The 20-byte ScanContext layout is compile-time checked. Adapters initialize callback pointers and the string/stream input pointer, then delegate to the pinned scan core. Its entry performs a byte write clearing EOF before callback dispatch; the restored callbacks read that resulting byte, while restored C never reads the remaining scratch bytes. The string getter promotes the unsigned input byte and marks EOF at the terminator. String pushback uses explicit unsigned address subtraction, preserving the original DEC without forming a before-object pointer through C pointer arithmetic. Variadic adapters use the previously qualified Watcom caller-stack argument cursor contract.

The file getter preserves signed positive-count, pushback-state and carriage-return/control-Z checks before direct buffered access. Slow reads use the original fgetc binding; pushback delegates to the original ungetc binding. Every fast/slow result is initialized in EBX before EOF processing. There is no call or EBX write between that initialization and the final register-only getter, which preserves the original MOV EAX,EBX. The first natural callback emitted 154 bytes, explicit control/operand lifetimes emitted 162, and the final complete section qualifies at 164. Evidence, including shared headers, remains in ignored `work/omf-scan/variants/`.

## Far copy and stream cleanup

The seventh batch restores the 40-byte far-memory copy section and 105-byte I/O exit/close-all section, four complete routine bodies per image. Every byte in both audited ranges is an instruction; no embedded tables or authored inline instructions are counted. Compiler flags are `/4r /s /or /bt=dos /ms /r`. Both complete production objects match original bytes and LE tuples independently in both releases; cleanup has three LE sites per image. The periodic full gate passes all 27 tooling tests and both complete executable hashes, including LE serialization.

Far copy uses the compiler's `_fmemcpy` intrinsic with genuine far-pointer types and the original stack-passed count. The generated DS/ES preservation, pointer register words and callee stack cleanup all match. Standard copy validity and nonoverlap preconditions apply. Stream cleanup uses unsigned address comparisons instead of comparing unrelated C object pointers, and defined wrapping shift/add arithmetic for the 26-byte record stride. The original index is retained in EDX; offset steps and final doubling are initialized in EAX, lower bound in ESI, count in EBX and saved next link in ECX. Compiler tail merging preserves fcloseall's fallthrough into the private shared body and the earlier exit hook's call with zero. Count increments for each shutdown attempt, including standard-stream buffer cleanup with descriptor closure disabled.

The pinned standard-stream data has six flag words `1,2,2,3,2,0`, confirming its sentinel. The separate initializer also matches bytes/relocations in scratch, but is deliberately unregistered: after two failed allocations, the native fatal helper has a return path and the candidate would dereference a NULL link. Byte identity alone does not prove the requested defined C semantics. Full source/header/object/log/provenance and bound byte evidence remains under ignored `work/omf-life/variants/`.

## Complete stream seek and buffer update

The eighth batch restores the entire 318-byte fseek CODE section: the private 66-byte buffer-position helper and 252-byte public routine. Every byte is an instruction, with no tables or authored inline code. `/4r /s /or /bt=dos /ms /r` reproduces both original placements, including all relative call operands; there are no LE sites in this section. The actual production C object passes complete independent probes and both whole-executable gates.

The helper clears EOF and either adjusts the buffered position within the existing buffer or resets to its base. Position/count differences, negative relative seeks and absolute-offset arithmetic wrap explicitly as unsigned before conversion to the target signed representation. The public routine preserves the original flush/error/errno behavior, three origins, prior-count adjustment and handling of tell results. In particular it does not insert a new error return for failed tell when the original proceeds with the calculation.

The natural C probe emits 329 bytes. Verifying that the original tell wrapper preserves EBX/EDX allows a truthful EAX-only call contract, avoiding an unnecessary saved origin. Initialized EAX buffer loads recover reset scheduling (316 bytes); explicit EDX saved count and EDI target lifetimes recover the final absolute-position calculation (318). All register identities consume initialized values. Source/header/object/log/provenance and both complete bound payloads remain under ignored `work/omf-seek/variants/`.

## Complete close/shutdown and temporary-name section

The ninth batch restores the entire 323-byte fclose CODE section: public close 45 and shutdown 21, private hexadecimal conversion 12, temporary-name creation 101 and record cleanup 144 bytes. Every byte in the audited range is an instruction; there are no tables or authored inline instructions. `/4r /s /or /bt=dos /ms /r` reproduces both original placements, public/private entry offsets, relative calls and the single LE open-stream-list reference. The actual production object and both complete executables pass exact gates.

The filename needs at least 13 bytes. It contains four low PID hex digits and an eight-bit file tag; the cursor moves from name+4 down to name, remaining within the output array. PID shifts and the hex helper's addition use unsigned arithmetic. A character result contract eliminates a needless integer-to-byte spill while retaining the original twelve-byte machine body. Initialized EBX PID and ESI/EDI base/tag identities plus one explicit volatile initial character write select the native order; they add no authored instructions or extra memory accesses.

Record cleanup preserves native flush/status aggregation, descriptor positioning, optional handle close, buffer release and temporary-file removal, including the ignored positioning/removal results. Its 13-byte local filename occupies the original 16-byte frame allocation. Byte 25 is read via the complete 26-byte BufferedStream containing the 20-byte prefix; it is the temporary-file tag, while byte 24 is the fallback character. The header comment now records both roles without changing layout. Cleanup saves its initialized status across stream-record release. Initial 327/335-byte candidates narrowed to323 after byte-return correction, then the independent entry scheduling was resolved. Complete source/header/object/log/provenance and both bound payloads remain under ignored `work/omf-close/variants/`.

## Complete character input, refill and buffer fill

The tenth batch restores the entire 356-byte fgetc CODE section: public character read 137, refill 47 and buffer fill 172 bytes. Every byte in the audited range is an instruction; no tables or authored inline code are counted. `/4r /s /or /bt=dos /ms /r` reproduces both original placements, all three entries and complete relative-call operands. There are no LE sites. The actual production C object and both complete executables pass exact gates.

Unread-count decrements wrap unsigned before target signed tests. The text path skips one carriage return and translates control-Z while preserving the original count/pointer state; binary input bypasses translation. Permission failure still reaches the common translation check with -1. Refill advances only after a positive fill count, establishing the byte access bounds. Buffer fill retains the console-echo special case, selected-stream flush mask, descriptor read count and EOF/error flags. A failed console echo remains EOF; negative descriptor read count becomes zero plus error. The explicit volatile zero-count store retains one native memory access, with no added store/read.

The initial 360-byte candidate differs by two extra EAX cursor/LEA read sequences and independent fill ordering. Initialized EBX byte-read cursors restore both pointer-read sequences within the native 137-byte body; refill already matches 47 bytes. The EDX reset pointer, DH/EAX flag-word lifetimes and negative-read count-store order recover the 172-byte fill body. All register helpers consume initialized values; byte promotion does not read uninitialized upper bits. Source/header/object/log/provenance and both complete bound payloads remain under ignored `work/omf-get/variants/`.

## Per-stream formatting and counted-output callback

The eleventh batch restores the complete 144-byte fprtf section: a 17-byte output callback and 127-byte public adapter. Every byte in the audited range is an instruction, with no embedded data or authored inline code. `/4r /s /or /bt=dos` reproduces both original placements and the single LE callback-pointer site. The actual production object and both whole executables pass exact gates.

The source-owned native stream_formatter initializes its callback context's stream field and count before dispatch. The C callback therefore reads initialized state, emits a character through the pinned fputc binding and increments the unsigned count, including after a failed character write as native. The public adapter clears/saves/restores the original EOF/error bits, temporarily changes buffering, delegates formatting, flushes when needed and returns -1 for a newly recorded stream error. Prior flags are merged back without changing the native return policy.

The earlier 144-byte candidate differed only in instruction order. The block-output research establishes an explicit byte lifetime: capture the masked value in AL, form its OR result, then initialize the real EDI boolean and store the byte. The restore path similarly separates the BL capture/OR. These register-only identities use initialized values and contain no authored instructions and declare no artificial clobbers. The final full section qualifies in both releases. Evidence is retained under ignored `work/omf-scan/variants/format/`; the much larger fwrite candidate remains unregistered.

## Complete block input

The twelfth batch restores the entire 475-byte fread CODE section, one complete public routine per image. Every byte is an instruction; there are no embedded tables, gaps or authored instructions. `/4r /s /or /bt=dos /ms /r` reproduces both original placements and all relative calls; the section has no LE sites. The actual production object passes both independent complete-section probes. The full acceptance gate checks both pinned executables and all 27 tooling tests.

The binary path first copies existing buffered input, then selects direct reads or the original fill helper. Direct buffered reads round down to a multiple of 512 only above 512; unbuffered reads retain the full remaining request. Failed descriptor reads mark error, zero reads mark EOF, and both preserve the already-read item count. The text path skips one CR, checks Ctrl-Z after that optional second read, and marks EOF without counting the sentinel. It preserves the native partially consumed stream state. Count/product arithmetic wraps unsigned. A nonzero wrapped product guarantees a nonzero item-size divisor. Ordinary valid stream/buffer and nonoverlapping memcpy preconditions apply; successful descriptor reads return at most the requested count, and the qualified fill helper publishes a positive count before a buffered byte is consumed.

The volatile two-word read/remaining state preserves the original stack layout and access order without adding memory operations. Every register getter is initialized in the complete context: EDX by the buffered count or output pointer, EBX by the request length or unsigned output-end address, and EAX by the current input pointer before the AL byte load. AND255 then clears its already-defined upper pointer bits. Both fill calls preserve EBX/EDX; the complete text path has no intervening use that overwrites the end/cursor. The final destination/AL byte selection is explicitly sequenced. All helpers are register-only contracts with no authored instructions or artificial clobbers.

The initial ordinary byte-promotion/union/mask group emits483/501/493 bytes. Register-lifetime probes recover the copy block and byte extraction, then remove direct-length and output-cursor spills (510/493/483). Auditing the EBX boundary lifetime and sequencing the final pointer/byte operands removes the final spill and qualifies475. Full source/header/object/log/provenance and both bound payloads remain under ignored `work/omf-read/variants/`.

## Complete string output

The thirteenth batch restores the complete123-byte fputs CODE section, one routine per image. Every byte is an instruction, with no tables, gaps or authored instructions. `/4r /s /or /bt=dos` reproduces both original placements and all relative calls; there are no LE sites. Both actual production-object probes and whole-executable gates pass. Tooling is unchanged; the preceding full gate passed all27 tests.

The routine allocates a missing buffer, temporarily changes buffering when needed, writes each unsigned input character, restores the original buffering bits and flushes only after successful output. It returns -1 on character failure, propagates flush status, and otherwise returns the original byte count. Empty strings and the allocation helper's fallback buffer retain native behavior. Address subtraction is unsigned before conversion to the pinned32-bit signed return representation, avoiding signed ptrdiff overflow on long valid strings.

The previous123-byte probe hoisted the allocation argument into EAX before the NULL check. Keeping the stream only in its initialized EBX state removes that hoist and the old extra ESI copy. The first new probe emits124 because it rereads the buffering byte; capturing the single AH mode read before its condition recovers123. Allocator, character output and flush preserve EBX, and character output preserves the ECX text cursor. All byte/register helpers consume initialized values, emit no authored instructions and declare no artificial clobbers. Complete source/header/object/log/provenance and both bound payloads remain under ignored `work/omf-fputs/variants/`.

## Complete termination adapters and floating-support failure

The fourteenth batch restores three complete sections: noefgfmt18, xmsg34 and exit47 instruction bytes per release. These contain six complete bodies: the missing-floating-support callback; the direct message-exit thunk and conditional fatal handler; the null interrupt-exit hook, ordinary exit adapter and quick-exit adapter. Every byte in these ranges is an instruction. The debugger-hook WVIDEO signature is in a different, unreplaced section and earns no credit. `/4r /s /or /bt=dos /ms /r` reproduces both placements, all original entry offsets and relative transfers. Floating-support failure has one LE message-pointer site, fatal has zero, and exit has four LE hook/entry sites per image. All actual production objects pass independent complete-section probes and both whole-executable gates; the periodic full gate also passes all27 tests.

The floating-error message remains the original NUL-terminated CONST string. The conditional fatal handler converts its initialized near message pointer to the actual EAX/DX far-pointer ABI through compiler-generated selector setup. The native debugger hook changes EAX/EDX, preserves EBX/ECX, and returns1 after its handled breakpoint path or0 when absent. The C handler retains that handled return. It is not declared non-returning, so the previously rejected initializer NULL-link path remains unqualified.

The native startup message-exit callee writes the message, invokes finalizers and reaches DOS INT21/AH4C. Its ordinary C declaration retains the original CALL; adding an aborts hint changes that CALL to JMP and fails the exact gate. Removing that optional hint recovers the34-byte section without a custom clobber assertion. The independent process-exit target begins at startup section+655, jumps into finalizer/termination dispatch and has no normal return. Only that callee is marked aborts in the exit adapter, recovering its native tail transfer. Original startup is still opaque and unreplaced.

Exit preserves the callback order, saved status and both interrupt-cleanup calls, including the second one in quick exit. The bodies contain no authored instructions or fake ABI operands. Full sources, objects, logs, compiler/process provenance and both bound payloads remain under ignored `work/omf-terminate/variants/`.

## Complete signed and unsigned integer conversion

The fifteenth batch restores the entire 467-byte strtol CODE section: a private 355-byte parser, the 10-byte unsigned wrapper, the 8-byte signed wrapper sharing the previous call/return tail, and a private 94-byte digit converter. All bytes are instructions, with no embedded tables or padding. `/4r /s /or /bt=dos /ms /r` reproduces both placements, all four entry offsets and two LE data sites per image. The actual production C object passes both independent complete-section probes. Full acceptance checks both pinned executables and all 28 tooling tests.

Whitespace, optional sign, auto-radix and hexadecimal prefix processing retain the native behavior. Radix is checked in 2..36 before indexing. The original threshold object is exactly 140 bytes: 35 unsigned values for radices 2..36, independently checked to equal UINT32_MAX/radix. Therefore the aligned byte offset is radix*4-8, in 0..136; subtraction occurs before pointer addition, so no intermediate pointer goes before or beyond the table. The 257-byte character-classification object is also independently checked; the byte-index increment wraps explicitly before lookup. Both original DATA objects remain unreplaced and receive no C instruction credit.

Accumulation and negation use unsigned wrapping, with the original threshold/wrap checks, signed minimum/maximum handling and errno values. A failed conversion restores the original input end pointer, including before skipped whitespace or prefix. Each prefix lookahead follows a non-NUL '0', ensuring the next byte exists. Ordinary valid NUL-terminated input and writable non-NULL end-pointer preconditions apply. Signed results use the pinned 32-bit two's-complement conversion, avoiding undefined signed overflow.

A four-byte EndPhase union is passed by value in the original EDX argument word. Its pointer member is used for the real end-output stores; only after the last store is it overwritten with the signed-saturation mode. This keeps the actual EBP lifetime and entry-copy order without a fabricated pointer or dummy operand. A four-byte Classification union carries the initialized masked zero word out of whitespace processing, then replaces its low byte with the captured sign; the full word remains initialized. Both union widths and the 12-byte volatile parser state are compile-time checked. EAX/EDX/EDI and CH/CL getters consume initialized states verified in the complete disassembly. They contain no authored instructions or artificial clobbers.

Initial probes emit 444/469/467 bytes; the first also has an incorrect table addend and is not accepted. Correct indexing, full-width comparisons, digit lifetimes and the two phase/classification unions recover every operation. One local variant reverses two entry moves; another fixes that order but uses EDX rather than EBP for saturation. Nonconstant aggregate initialization is rejected by this C compiler and retained as failed evidence. Passing the genuine EndPhase union in the original four-register ABI qualifies on the next probe. Full evidence remains under ignored `work/omf-integer/variants/`.

Independent OMF LPUBDEF inspection verifies private offsets 0 and 373; global wrapper entries are 355 and 365. Production C binding now reads local as well as global entries, rejecting any registered private target that differs from its compiled offset. Ordinary original-object public enumeration remains unchanged. The new regression exercises 16-bit and 32-bit local-entry records, rejects a misplaced binding, and accepts the correct one. All four parser entries have explicit checked bindings.

## Complete floating special-value formatting and pinned literals

The sixteenth batch restores the complete 146-byte nan_inf CODE section, one routine per image. All bytes are instructions. `/4r /s /or /bt=dos /ms /r /fpi87` reproduces both placements, the all-stack argument order, callee RET 12, register preservation and two LE literal-pointer sites. The actual production object passes both complete-section probes and both whole-executable gates. Full acceptance also passes all 32 tooling tests. General strtod conversion remains unreplaced.

The source views the pinned little-endian binary64 object through a union of four unsigned halfwords. Widths are compile-time checked. All-ones exponent bits select the special case; a zero fraction spells inf, otherwise nan, with the original negative prefix. Finite input returns zero without modifying the output. Special input needs a writable buffer for the spelling and NUL, at least five bytes for a negative value. Union representation access avoids pointer aliasing and double-to-integer conversion. The generated routine copies the input with integer moves and adds no floating arithmetic or exceptions.

The output pointer's true parameter home restores its early EBX load. The sign mask is factored as 0xff00 followed by 0x80ff, exactly 0x8000, around real destination selection. Materializing the full unsigned sign only afterward preserves the mask's condition flags. Fraction-word merges and EAX0/1 result selectors retain the native registers and return. All ABI helpers consume initialized words or halfwords, emit no authored instructions, and declare no artificial clobbers. Initial bounded groups emit156/138/143, then143/153/148, then146/148/146. The accepted complete source and every failed variant, compiler/object/log/process provenance and both bound payloads remain under ignored `work/omf-float/variants/nan/`.

The two C string literals compile to the exact original eight bytes, inf/NUL/nan/NUL. Literal strcpy is a compiler intrinsic and expands to the original DWORD load/store; general memcpy instead emitted a different REP/ES sequence. The production linker retains original CONST, but now validates the compiled literal section's bytes, length, DATA class, name and segment binding before placing CODE. `data_sections` explicitly pairs compiled and pinned original section 2. The eight original DATA bytes receive no C instruction credit.

This closes a concrete source-fidelity gap: changing only a same-length literal could otherwise leave CODE unchanged while its binding still selected old native DATA. Referenced owned DATA/BSS cannot silently bypass validation through either section or local-symbol fixups. Missing mappings or pinned original modules, wrong segment or owned-symbol offsets, altered bytes/classes/names and DATA relocations fail closed; relocated DATA and BSS replacement remain unsupported. The new regressions include a changed literal with identical CODE and retain all preceding private-entry and original-input checks.

## Floating scanner conversion callback (`rtcnvs2d`)

The entire 14-byte `cnvs2d-d0e325837432.obj` CODE section is compiler-generated C. EAX is the input string, EDX the writable double result pointer. The callback preserves EBX while using it across the call, supplies a null EDX end-pointer argument, calls the unchanged general decimal parser, stores its x87 ST(0) return with FSTP, and returns. The explicit parser contract takes EAX/EDX, returns ST(0), and modifies EAX/EDX while preserving the other general registers, as verified in the original 499-byte section. This preserves conversion results and range-error side effects; no parser implementation or enlarged input domain is claimed here. The input must meet the existing parser contract and the output must address a naturally aligned writable double. There are no literals, tables or authored instructions. Both placements have one relative call fixup and no LE relocation sites; the callback entry binding is checked too. Every byte in `[0,14]` is an instruction. Focused complete byte/fixup comparison and whole-executable validation are required for acceptance.

## Time-seeded random utility (`random`)

The complete 227-byte `random.c-6153148cbd43.obj` CODE section now comes from `src/game/random.c`, compiled with pinned Watcom 10.5 `/5r /s /ot /or /bt=dos /mf /r`. All six original entries are checked: GetRandomNumberSeed at 0, InitializeRandomNumberGenerator at56, SetRandomNumberIndex at164, GetRandomNumberIndex at172, GameRandom at180 and Random at204. The entire bound CODE and all13 OMF fixups (three relative calls and ten absolute sites) match in both releases, including all ten serialized LE sites. Exact whole-executable verification passes too.

The DOS helper writes hour/minute/second/hundredth bytes at0/1/2/3 before return. The original `gtime386-d2c3f1687278.obj` implementation at+27 saves EBX/ECX/EDX, writes all four output fields and returns zero in EAX; other GP registers are untouched. The C declaration therefore truthfully modifies EAX only. Both local time records are fully initialized before use. Each product is bounded by 255 cubed (16,581,375), even without relying on narrower DOS clock limits, so signed multiplication and remainder by2048 cannot overflow or divide by zero. Register-only EAX/EDX product and EBX divisor selectors express actual operands, with no authored instructions. The original two time calls in initialization, including their separate index stores, are preserved.

Index setters/getters retain all 32 bits. Each random-byte generator adds1 as unsigned 32-bit, masks with2047 and reads one byte within the original2048-byte RandomTable. The byte result is in AL; upper EAX bits are outside that return contract. Original2052-byte DATA (table plus private sndindex at+2048) and four-byte BSS rndindex remain untouched and receive no C credit. Width assertions establish four-byte unsigned indexes and the four-byte time record. No C DATA definitions or alternate initializers are introduced.

Audited instruction metadata uses `[offset,length]`, not end offsets: `[0,162]`, `[164,6]`, `[172,6]`, `[180,23]`, `[204,23]`. This credits220 instruction bytes per release. Compiler MOV EAX,EAX/NOP alignment at162..163,170..171,178..179 and 203 is reproduced exactly but classified as seven bytes of padding. No padding is credited as restored instructions.

The initial complete variants263/215/219 exposed selector barriers, reversed local homes and processor-dependent promotion/alignment. A real two-element time array fixes storage order; ordinary bounded products followed by whole-product identities allow independent zero/load scheduling. The documented Pentium mode recovers four-byte entry alignment and XOR/byte loads; 386 mode instead selects MOVZX, and 486 speed mode aligns functions to16. A final independent operand-order change fixes the second seed's minute/second loads. Complete source/object/log/provenance/process records and both bound payloads remain under ignored `work/omf-random/variants/`. This qualifies this module's compiler mode; it does not establish one compiler mode for every EPB object.

The final production unit uses flat model `/mf`. A small-model research probe produced identical bound bytes/LE sites but target-frame OMF fixups `(5,None)`; the original uses the flat group frame `(1,2)`. Flat model preserves all13 normalized OMF fixup tuples exactly, including their original frame identities and named external targets, without changing any CODE byte. This additional check is distinct from the final LE gate. Do not describe the earlier small-model probe as raw OMF identity.

## Floor conversion (`rtfloor`)

The complete 60-byte `floor-408db2d2d240.obj` CODE section is ordinary C: call the unchanged modf helper, subtract 1.0 from its stored integral part only when the returned fraction is negative, then return that integral part. Pinned Watcom 10.5 `/4r /s /or /of /bt=dos /ms /r /fpi87` reproduces every CODE byte and the full bound relocation evidence in both releases. All 60 bytes are instructions. The root entry binding is checked. There is one relative modf call and one absolute constant pointer (one serialized LE site).

Both functions use stack arguments and return in x87 ST(0). Floor consumes one 8-byte double and returns with RET 8, saving/restoring EBP/EAX/EBX/EDX as actually used. The original 25-byte modf implementation consumes an 8-byte double and a four-byte integral-output pointer with RET 12, preserves EAX and all other GP registers, and stores the integral part before every returning path. Its 29-byte __CHP helper only changes/restores x87 control state and uses/discards stack copies of EAX without changing any GP register. The external C contract therefore truthfully preserves all GP registers. No invented private return or authored instructions are used.

The integral result is initialized by the helper before use. The comparison and subtraction compile to the original floating operations, preserving the native rounding environment and helper behavior for finite values, signed zeros, infinities and NaNs; no alternate modf or exceptional-value policy is introduced. An eight-byte double width assertion pins the representation size. The compiler emits FLDZ for the comparison and the original FADD through the eight-byte binary64 minus-one literal, raw bytes `000000000000f0bf`. The literal gate validates compiled/original CONST section 2 bytes, length, class, name, binding and absence of DATA relocations. Original CONST is retained and its eight bytes receive no C instruction credit. Both whole executables and all 32 tooling regressions pass at the full acceptance gate.

## Math-error pipeline (`rtmerr`, `rtmath2e`, `rtmath87`, `rtpowerr`, `rtlogerr`)

Five complete historical CODE sections restore 674 instruction bytes and eight bodies per release: callback setter, reporter and dispatcher (125); unary/two-argument record construction (229); general x87 adapter (123); power adapter (137); logarithm adapter (60). Every byte is an instruction, with no embedded tables or alignment gaps. All original public/private entry bindings remain checked. All 21 normalized CODE OMF fixups match in location, width, relative/absolute form, frame identity, named target and displacement:12/6/1/1/1 respectively. The sections have 4/4/0/0/0 LE sites in each release. Both whole executables and all 32 tooling tests pass after production integration.

`mathctx.h` pins the common 32-byte record: kind at 0, name pointer at 4, double arguments at 8/16 and result at 24. Width checks establish four-byte int/object/function pointers, eight-byte double and the eight-byte binary64 union; the record has no padding. Callbacks use the Watcom one-pointer-in-EAX/int-in-EAX ABI, preserving the remaining GP registers. A nonzero callback result accepts its updated result without default reporting or errno changes. An unhandled record retains kind 1..6 and a readable name; the handler prints the original kind text, ` in `, function name and newline to standard stream 2, then sets EDOM for kind 1 or ERANGE otherwise and reloads the result. Setter assignment itself retains original behavior for all pointer values; invoking the handler requires a callable callback, as the native indirect call does.

The original callback slot at retail object 3+83368 is initialized by remaining_runtime section 25's relocation at+284 to the section 10 thunk (object 1+645424). That thunk tail-jumps to the already-restored `crtinit` zero-return entry at virtual 711222. The new complete native-source `mcbthunk` unit preserves this exact five-byte jump while providing a C callback with the correct one-pointer signature and an ordinary call to the no-argument status function. Its argument is intentionally ignored. This separates the callback and status function types without a mismatched C function-pointer call. Both thunk placements and target/own-entry bindings pass complete probes. It removes five standalone assembly bytes per release in addition to the 674 historical CODE bytes; its compiler tail jump contains no authored instructions.

The reporter's source owns the complete original 138-byte message block, including six NUL-terminated messages and its final five-byte separator at offset 133. The anonymous literal plus 133 reproduces the native CONST-section relocation form. The production data gate independently requires exact compiled/original section 2 bytes, length, DATA class, name, segment binding and absence of DATA relocations. All 138 original CONST bytes remain in the executable and receive no C instruction credit. The external Msgs array is the unchanged seven-pointer CONST2 table, with valid entries 1..6 pointing to these strings. The relocated pointer table and callback DATA remain original; no unsupported relocated-DATA replacement is introduced.

The constructor's internal tag contract requires `(flags & 31)` in 1..23 and at least one class bit in 0x0fc0. These are the original bounded table/error-kind preconditions. Class priority is 0x40->1,0x80->2,0x100->3,0x800->4,0x200->6,0x400->5. Result priority is negative huge, zero, one, positive huge, otherwise the second argument. Both argument doubles and every record field are initialized before dispatch. Original MathFuncNames DATA has 23 four-byte pointers into 108 bytes of NUL-terminated names; the catalog and concrete OMF/runtime references were independently checked in both releases, including both virtual call addresses and object-relative pointers. The unary wrapper passes the same readable double for both argument slots. The actual adapters always supply a class bit and valid function ID (the native catalog includes acos/asin/sqrt, exp/cosh/sinh, pow, acosh and log2/log/log10). The retained HugeValue is binary64 positive infinity, bits 0x7ff0000000000000, verified in `library_literals.asm` rather than inferred from a modern HUGE_VAL definition.

The stack adapters preserve all GP registers and return in ST(0), with RET 12/20/12 for general/power/logarithm. General domain tags initialize the entire EAX word through a typed byte promotion before AH changes; the alternate path initializes EDX with the function code and EBX before BH changes. EDX becomes an argument pointer only after its code phase ends. Both paths initialize EAX/EDX before the shared call. Power's error-byte getters occur only after a full EAX initialization and before any floating status write to AX. Its negated comparisons preserve the observed unordered/NaN paths. Logarithm takes the same eight-byte stack payload as an explicit binary64 union, reads initialized unsigned words for signed-zero classification, and passes the unchanged value member by address. No source-level out-of-bounds reads, signed overflow, uninitialized accepted state or authored instructions are used.

Ordinary C first reproduced the 125- and 229-byte sections. A whole anonymous message literal also recovered the original raw relocation form, rather than only identical bound bytes. General/power/log adapter variants 124/147/55 and 122/139/60 isolated shared result storage, branch ordering and register copies. A single common result return removes duplicate floating temporaries; the general switch reproduces the native grouped cases. Explicit initialized flag/argument phases and removal of the retained power-code scalar reproduce 123/137, while typed word selectors reproduce 60. Complete sources, headers, objects, logs, compiler/process provenance, CODE fixup audits, original catalogs and both-release evidence are retained under `work/omf-matherr/`; no failed variant receives credit.

## Complete signal dispatch and installation (`rtsignal`)

The complete 438-byte CODE section of `signl-912870f1e893.obj` (SHA-256 `912870f1e8930b77fbf5b54acd19bef6032c5d1dfb5b4f9684f11f59029d07d0`) now comes from `src/runtime/rtsignal.c` and `sigctx.h`, compiled with `/4r /s /or /bt=dos /ms /r`. Four checked entries are abort trampoline0, FPE dispatcher10, signal installer63 and raise244. Instruction ranges `[0,196]` and `[244,194]` credit390 bytes; the twelve-entry dispatch table at196..243 is reproduced but its48 bytes receive no C credit. The table's CODE-relative targets are307,286,394,318,394,394,359,394,394,394,394,394. Complete production probes preserve all34 normalized CODE OMF fixups, including own-section table references, and all23 LE sites per image. Full validation reproduces both pinned executables and passes32 tooling tests. Doctor confirms current input/output identities.

The original target SIGNAL.H defines one int argument for a signal callback and sentinel function-pointer values1/2/3 (ignore/default/error). Its SHA-256 is `3feffb63bc325803d61e90f2934ed5d8380f51dfaa2c68b7b4e44ae9211d2c7f`; the reference is retained locally rather than redistributed. Width assertions establish four-byte int and function pointers. FPE dispatch passes signal2 in EAX and the original exception subcode in EDX as additional ABI context. Its C callback retains the single-int signature; an ABI-aware callback may consume EDX. No incompatible two-argument function-pointer call is introduced. The incoming_code getter reads the initialized root EAX parameter after EDX-only filtering and before any EAX overwrite. Typed EDX/ESI selectors contain no authored instructions or artificial clobbers. Resetting the handler precedes invocation, as in the native section.

Installation validates1..12 before indexing; any other int sets errno9 and returns SIG_ERR. It installs the abort trampoline, retains the exact INT23/control-break/FPE helper choices for default/error/other actions, then returns the previous table entry. Assignment itself preserves native acceptance of nullable/sentinel values; invoking a non-sentinel entry requires a callable handler. No new NULL check or alternate failure behavior is invented.

Raise preserves the original table-before-switch load. Its supported source domain is0..12: the twelve signals plus the bounded invalid-zero case returning-1. Negative and above12 are outside the native table contract; safe arbitrary-int behavior is not claimed. Original code references are the abort trampoline (1) and sigsy's interrupt handlers (4 and7), whose immediate EAX arguments were independently inspected. FPE uses subcode0x8c. Abort's default calls the native termination helper, which may return, and then follows the native INT23 fallthrough. Callable actions reset the table to default before invocation; INT23/control-break restore precedes callback dispatch. All original sentinel comparisons and zero/-1 results remain intact.

The installer holds the new action in EDX across helper calls. Original sigsy restore helpers save EBX/ECX/EDX/EBP and restore all shared-return paths; grab helpers save EBX/ECX/EDX and restore each return. Other GP registers are preserved by their observed code and underlying helper ABI. The five-byte __grab_fpe thunk at retail711020 jumps to the initialization entry711225. That entry saves EBX/ECX, calls __Init_FPE_handler at711274 and __Enable_FPE at711460. The former either returns after comparisons or saves/restores EAX/EBX/ECX/EDX/ES/DS around installation; the latter only updates the stack/FPU control word. Thus the full native chain preserves EDX and the other non-EAX general registers, as declared. FPU-control side effects are intentional and no floating-environment purity is claimed. The termination helper separately saves/restores EDX around its potentially returning fatal-report call.

The first438-byte probe retained wrong FPE register scheduling and a compensating compiler NOP; it was not accepted. Keeping the action in EDX while transferring the initialized incoming EAX only after filtering reproduces all438 bytes without padding. The production source/header renaming and explicit root EAX ABI also pass. Source/header/object/log/compiler/process evidence, normalized fixups, original header identity and concrete raise callers remain in ignored `work/omf-signal/production/`. No failed variant or dispatch-table byte receives C instruction credit.
