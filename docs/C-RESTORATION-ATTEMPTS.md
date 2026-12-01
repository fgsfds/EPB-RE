# Unresolved C restoration attempts

## CRT decimal parsing (`runtime_stream_byte`, `runtime_stream_char`)

Watcom 10.5 `/4r /s /or /bt=dos`: explicit initialized unions were tested after the trimming-helper result. Initializing from the text address, zero, or an EDX zero identity produces 135/137/139 bytes versus 109. The compiler moves the text pointer to ESI and shuttles the union through EAX; forcing the byte increment into DL does not fix the full-word allocation. Three complete variants and both releases' raw byte/LE comparisons are archived in `work/parser-union/variants/`. Earlier mask/sign-widening variants remain in `work/round3/`. No production registration or coverage credit. Next useful question: isolate an initialized word with its low byte in EDX without carrying a union across the loop or introducing a full-word startup initialization absent in the native routine.

## Update sound-sprite scan (395 instruction bytes)

Source/object/log/provenance variants are archived under `work/round5/variants/` with Watcom 10.5 `/4r /s /ot /bt=dos`. Capturing the tile and initialized sprite ID through one ABI operation fixes the load-order mismatch. Subsequent probes expose a substantive lifetime issue: a local owner can overwrite the ECX loop counter; a hidden EDX owner can be overwritten by the sound-flag load. The latter emits 396 bytes instead of 395 because MOV/TEST replaces the original memory CMP. Volatile flag access does not resolve it. Making both values ordinary C locals changes loop allocation and adds a frame (361 bytes). All remain scratch-only with no coverage credit. Next useful question is preserving owner/counter liveness while selecting the direct flag-memory comparison; do not treat the one-byte size gap as merely an encoding issue.

## Player-state sound dispatch (196 instruction bytes)

Watcom 10.5 `/4r /s /ot /bt=dos`: direct-call and common-call switches emit 158 bytes, pruning the no-sound tiles. Distinct truthful AX consumers still emit 186 bytes with the wrong first comparison (0xa46 rather than 0x7fd). Explicit ordered guards emit 221 bytes with redundant comparisons. Variants are archived in `work/player-sound/variants/` and `work/player-arms/variants/`; no coverage credit. Next question: recover the original comparison-tree construction without artificial side effects or redundant guards.

## Sprite drawing wrapper (164 instruction bytes)

Watcom 10.5 `/4r /s /ot /bt=dos`: ordinary C matches the size but reads the flag in AH too early and allocates the angle to EAX. Volatile stack-backed shade and flag inputs retain the native stores; an ECX angle identity still schedules sign extension too early (164 bytes). Separate branch-local ECX identities emit 161 bytes and swap the saved x/y registers at +7. Three variants are archived in `work/draw-sprite/variants/`. Next question: enforce real input lifetimes and angle-call ABI without adding an addressable temporary. No production registration or coverage credit.

## Interrupt enable (2 instruction bytes)

The pure `_enable` intrinsic emits STI, CLD, RET (3 bytes) rather than STI, RET under `/4r /s /or /bt=dos`. `_disable` matches and is registered separately. Preserve `work/machine-leaves/variants/` evidence; next question is whether a documented compiler mode permits the original direction-flag contract. Do not hide a handwritten STI in C and count it as restored C.

## Fixed-point digit output (99 bytes with a shared return)

The exponent writer and its setter now qualify as `exphead`; the adjacent fixed writer remains unregistered. Watcom 10.5 `/4r /s /or /bt=dos` emits 109 bytes for the fixed writer when its counter is correctly placed in ESI, versus the native 99-byte body that also branches to the preceding exponent epilogue at +167. The early return uses LEA ECX plus MOV EAX,ECX; the final return adds MOV ECX,EAX / MOV EAX,ECX instead of sharing POP ESI/RET. Explicit pointer/integer return contracts and separating stores from pointer increments do not remove these copies. Dropping the ESI identity instead moves the digit pointer to ESI and the counter to EDX. Speed optimization adds alignment and does not qualify. Complete hypothesis groups are archived under `work/numeric-format/variants/`. Next useful question: express the initialized output-pointer return lifetime without extra ECX transfers, while preserving the counter and two distinct byte-register loads. No fixed-writer coverage credit.

## Player diagnostic display (713 instruction bytes)

The eleven pinned format labels and 1014-byte record stride are recovered. Separate packed long/short/byte field views retain each original field-base LE relocation; a single absolute player pointer hoists the base and does not qualify. Conservative four-register draw clobbers and staged initialized arguments reproduce the row setup. The final pure-C probe in `work/player-debug/variants/` is 711 versus 713 bytes: EBP is not allocated for the first X vararg, so its PUSH/POP disappear. Explicit EAX signed-index promotion fixes a separate CWDE/MOVSX mismatch. Declaring a register X local or volatile field does not select EBP. EBP auxiliary inputs are compiler-rejected; a legal public-return loader remains out of line even with `/oe=100`. A single explicit inline load also changes allocation/preservation and does not qualify. No production registration, inline assembly or coverage credit.

Earlier probes assigning and reading an ordinary row local in different arguments of the same call are invalid as defined C; do not reuse them. The retained candidate uses an initialized ESI selector/getter and avoids that unsequenced scalar access. Its actual compiled order and all getter lifetimes still require full acceptance. Next useful question: recover natural EBP allocation with real initialized C lifetimes, without introducing a private frame, uninitialized incoming registers or another near-match exception. Full source/object/log/provenance variants, including rejected compiler logs, stay under `work/player-debug/`.

## Buffered CRT allocation and pushback

`work/omf-buffer/variants/` retains source/header/object/log/provenance and both bound payloads. Allocator variants120/119/119 bytes fail native119: saved CL/CH flags remove a reload, but capacity-store/AND/LEA ordering first differs at+0x47. A subsequent volatile capacity store retains119 bytes but moves the first mismatch to+0x44; it does not recover the ordering. Next: preserve the masked-flag and fallback-pointer lifetimes with that exact schedule. Ungetc variants135/128 versus130 retain the correct guarded behavior; EBP increment and EAX pointer allocation still differ. An EBP-input identity is compiler-rejected (E1122), reconfirming an existing limitation; do not retry it. Next: ordinary initialized C locals for those lifetimes. These two routines remain unregistered and uncredited. Fputs now qualifies separately: removing the persistent stream scalar after initializing EBX fixes the argument hoist, and retaining the single AH mode read removes the extra reload. See the historical-section audit. Fputc and descriptor-mode sections also qualify separately.

## Case-insensitive string comparisons

`work/omf-strings/variants/` retains unqualified stricmp/strnicmp probes. AL/AH-constrained byte variants emit75/88 versus native71/83. Full ECX/EBX integer promotion selects the intended range-comparison width but spills a byte, emitting87/97. Unconstrained natural C folds through byte comparisons and emits57/66. Later free byte allocation with full comparison/difference interfaces reduces the probes to69/81, but reverses AL/AH; reversing independent loads changes ordering without fixing allocation, while a single forced AL input spills again (87/99). Next: preserve the paired AL/AH values while expressing the original full-register signed character-range comparisons, without a stack spill. No production registration or coverage credit.

## strcpy intrinsic

`work/omf-misc/variants/copy/` retains the Watcom10.5 `/4r /s /or /bt=dos /ms /r` probe:37 versus native31 bytes. The intrinsic uses ESI/EDI and an extra saved-return sequence rather than EAX/EDX/CL. Other string intrinsics in this mode qualify. Next: ordinary unrolled C or a documented intrinsic variant preserving the native input/return lifetimes, without authored push/pop. No production registration or coverage credit.

## Stream initialization failure path and tokenization

`work/omf-life/variants/` retains complete source/header/object/log/provenance and both bound payloads. Initializer119 matches both images after explicit bottom-test layout and a volatile masked flag store. It is still unqualified as defined C: two NULL allocation results can be followed by a returning native fatal-error helper, then a C null-link dereference. The original helper's conditional return was inspected; do not label it noreturn. Next: audit/model that failure-handler-return path without inventing ABI guarantees or undefined pointer accesses. Standard-table flags `1,2,2,3,2,0` are independently verified from pinned iob DATA. No initializer credit.

Tokenizer variants 163/164/166 versus native149 retain an extra ESI save and different character/return lifetimes. Explicit register-width indexes recover much of the native lookup loop; separate scan characters and delayed byte extension do not eliminate the save. Next: preserve the first-loop EAX character, second-loop EDX character and EBX token start without an extra copy or prematurely shared return. No registration or credit. Far copy and stream cleanup qualify separately.

## Additional string primitive probes

`work/omf-more/variants/` retains compiler intrinsic strcmp 42 versus native 161, intrinsic memset 30 versus 24, and ordinary unrolled strcpy 33 versus 31, under `/4r /s /or /bt=dos /ms /r`. The native strcmp is a distinct word-at-a-time algorithm; intrinsic fill expands inline rather than selecting the original helper; the copy retains a different saved-return/byte-register layout. Next: compare algorithm/ABI-specific source or documented intrinsic forms before adding more allocation guesses. No registration or coverage credit.

The [shared diagnostic source](BUILD-SOURCE-REFERENCES.md) now identifies Duke's eleven-row coords as the stronger lead and AM as an ammunition-slot hypothesis. Its isolated player layout differs from EPB (911 vs 1014); a short-color ABI variant emits 777 vs 713. No prior diagnostic candidate is requalified by this discovery.

## Buffered block output

`work/omf-block/variants/write/` retains full source/header/object/log/provenance and both bound payloads under `/4r /s /or /bt=dos /ms /r`. The new two-word saved/written state plus one scalar remaining count fixes stack slots and preserves SUB condition flags. Initialized ESI pointer identities around the flag-byte write restore the native copy-block order. The 448-byte candidate now differs only in divide-high XOR scheduling: native before the final flag OR/numerator load, generated after them. It remains unregistered with no C credit.

The bounded ordinary-tail group (448/448/448) removes selectors, retains only the divisor selector, then tries a normal flag-store-before-division form. None qualifies; the last chooses different merge registers and numerator-load ordering. Preserve the closest `work/omf-block/baseline-448.c`. Next: isolate the compiler's unsigned-division scheduling with genuine operand dependencies or obtain the matching CRT source. Do not add fake clobbers, unused zero operands or partial splices. Cursor/count updates after failed writes still wrap as unsigned integers. Its earlier byte-lifetime evidence separately resolved the output-format adapter.

## Stream-record allocation, recycling and purge

`work/omf-record/variants/record/` retains complete sources, headers, objects, logs, process/provenance and bound payloads. `/4r /s /or /bt=dos /ms /r`: ordinary/local-selector variants278/289 versus253 spill flags and reorder recycler branches. Initialized ESI link, ECX stream/slot and EDI flags lifetimes remove the frame; the253-byte variant still has slot/branch differences. The final bounded group252/252/252 (ECX cursor and labels, `/3r`, ordinary short local) reproduces every other native operation, but emits `OR EDI,3` at+0x22 instead of `OR DI,3`. That missing operand-size prefix shifts all subsequent offsets. No production registration or credit. Next: documented partial-word code selection with genuine low-half state; do not insert authored prefix bytes or filler. Keep `work/omf-record/baseline-252.c`. A separate isolated union-half/bitfield-half/masked-union group emits9/22/14 bytes with AL copies or extraction/merge operations, never the required OR DI. All three source/object/log/provenance sets are retained under `work/half-idioms/`; that group is stopped without credit.

## Near-heap release

`work/omf-heap/variants/free/` retains complete131/129-byte probes versus native130. The original I86.H register-only FP_SEG declaration reproduces the real near-to-far selector setup. Audited segmented_runtime MemFree preserves ECX/ESI/EDI/DS and the EBX heap, dirtying EAX/EDX. Natural pointer storage and explicit largest-block operands remove an unused initial copy and restore that comparison. The remaining candidate duplicates initial ECX into EBX and loads the post-free allocation rover into EAX instead of EBP, omitting EBP save/restore. No credit. Next: real pointer/heap/rover lifetimes; do not retry rejected EBP-input auxiliaries or introduce dummy liveness.

## Substring search bounds

`work/omf-search/variants/search/` retains an exact190-byte intrinsic-based strstr candidate, but it is deliberately unregistered. The native algorithm can pass a short candidate suffix to memcmp with the full pattern length. [C draft N1570](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf), sections7.24.4.1 and7.24.5.1, specifies the comparison span and separately gives memchr its sequential early-stop rule. The memchr-to-NUL operation is bounded by the valid text terminator; the memcmp call's full object bounds are not established for every suffix. Do not infer source-language safety merely from the intrinsic's first-mismatch machine stop.

The sole pinned caller is SoundScape Product-field parsing: retail call0x89a2e, seven-byte `SoundFX` pattern, field helper copying at most32 characters plus NUL into the caller's36-byte stack allocation. This does not prove seven readable object bytes at every possible found suffix. An unsigned-address-difference/strncmp alternative emits183 bytes with an external strncmp call rather than the native intrinsic comparison, so it also does not qualify. Next: a defined short-suffix comparison with matching compiler code, or a concrete complete caller/object-bound proof. Both byte and semantic gates remain required; no C credit.
