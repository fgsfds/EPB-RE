# Accepted restoration contracts and examples

The [registry](../tools/data/restoration-units.json) is authoritative for original identities, placements, flags, bindings, instruction ranges and authored-byte pins. C source/header comments hold the current per-module ABI and memory proofs. Use [the workflow](RESTORATION-WORKFLOW.md) for acceptance and [attempts](C-RESTORATION-ATTEMPTS.md) for unresolved minimization. Old checkpoint narratives and failed variants are not additional acceptance evidence.

## Reusable C patterns

| Area /examples | Contract worth preserving |
| --- | --- |
| [Stream prefix](../src/runtime/crtstrm.h), [full record](../src/runtime/crtfile.h) | Prefix20 bytes, packed complete record26, link8. iob has20 records/520 bytes; tmpfnext follows. Dynamic records allocate34 including the link. Never use sizeof(Stream) as the record stride. Packing permits unaligned fields. |
| [Flush](../src/runtime/rtflush.c), [block input](../src/runtime/rtfread.c), [seek](../src/runtime/rtseek.c) | EPB retries partial writes. Counts, transient failure cursors and negative seeks use unsigned wrap; guard buffer access before the handoff and preserve reset-load/store order. Fate's flush body is different. |
| [Buffer allocation](../src/runtime/ioalloc.c), [initialization](../src/runtime/rtifile.c) | Capacity0 chooses134/1/4096 by native mode priority. Failure selects the real internal fallback byte; prefix-to-record views are only for actual capacity/tail storage. Fatal can return, so nullable link stores stay machine operations. |
| [Near realloc](../src/runtime/rtreall.c) | Native shrink success bounds the fallback copy; retain failure restoration and unsigned header/size adjustments. Both original aliases enter at zero. |
| [Heap control exchange](../src/runtime/heapswap.c) | The exchanged word controls heap-region allocation; it is not a callback. Native segmented-runtime consumers test it. Preserve EDX through the actual EAX-only contract. |
| [Exit registration](../src/runtime/exitreg.c), [dispatch](../src/runtime/exitrun.c) | Publish callback before count. Set the reentrancy sentinel before reverse-order invocation and preserve the live callback slot across child calls. |
| [Formatting](../src/runtime/rtformat.c), [variadic wrapper](../src/runtime/rtfprint.c), [callback](../src/runtime/strcall.c) | Watcom flat stack slots are four bytes; the cursor is synchronous and caller-cleaned as declared. Callback character arrives full-width even if only one byte is stored. Preserve callback/argument preparation order. |
| [Integer parser](../src/runtime/rtstol.c) | Check radix2..36; threshold object140 bytes has35 DWORDs, offset radix*4-8 in0..136. Classification object257 bytes uses wrapped byte increment. Prefix lookahead follows non-NUL0; failed conversion restores the original end pointer. EndPhase changes from pointer to mode only after its last pointer use. |
| [Special float spelling](../src/runtime/rtnan.c), [floor](../src/runtime/rtfloor.c) | Binary64 union words classify NaN/Inf without floating arithmetic; negative spelling needs five writable bytes. Floor's modf contract uses stack arguments, ST0 return and preserved GP registers. __CHP restores x87 control state; do not replace it with an assumed C rounding mode. |
| [Math errors](../src/runtime/mathctx.h), [dispatcher](../src/runtime/rtmerr.c), [pow error](../src/runtime/rtpowerr.c) | Keep the actual packed exception layout, optional user-handler mutation, signed-zero/NaN tests, errno behavior and binary return path. Initialized byte/word phases do not justify arbitrary incoming register reads. |
| [Signals](../src/runtime/rtsignal.c), [signal context](../src/runtime/sigctx.h) | Header sentinels1/2/3 are ignore/default/error. Callback has one int argument; FPE subcode is extra EDX ABI context. Install accepts1..12; raise's reviewed domain is0..12, including invalid0. Reset handlers before invocation; preserve table-before-switch and returning termination fallthrough. |
| [Bounded ASCII comparison](../src/runtime/rtnicmp.c) | Keep native ASCII conversion, byte order, count/termination conditions and pointer spans; compiler intrinsic similarity is insufficient. |
| [Random utility](../src/game/random.c) | Per-module Pentium `/mf` profile preserves scheduling, four-byte alignment and original OMF group frames. Padding earns no C credit. This profile does not solve unrelated CRT probes. |
| [Tile dispatch](../src/game/tilea.c), [sprite trigger](../src/game/sprite_trigger.c) | Retail speed and update size profiles produce different trees. Preserve shared success returns and original alignment gaps; a relocated string operand is a pointer, not an integer ID. |
| [FPS display](../src/game/fps.c), [sound owners](../src/game/sound_owner.c) | Ring16/numerator1920; equal ticks skip division, elapsed/index arithmetic wraps. Sound-owner stride16 retail/44 update. Register phases must remain live across the complete draw/lookup sequence. |
| [Command-line options](../src/audio/useropts.c), [MPU-401](../src/audio/mpu401.c), [DPMI](../src/audio/dpmi.c) | Reused Duke source is independently qualified. Preserve original DATA, rollback/unlock order, unsigned port/region wrap and actual interrupt ABI. Notices and exact donor revisions are in [SOURCE.md](../src/audio/SOURCE.md). |
| [GUS UART](../src/audio/gusuart.c), [DMA](../src/audio/gusdma.c), [mixer](../src/audio/gusmixer.c) | These are EPB reconstructions, not donor imports. Preserve packed controller state, native shared masks/port widths, bounded counters and implicit flag/port-helper contracts documented beside the functions. |
| [GUS timer controls](../src/audio/gustimer.c) | Preserve the four-byte mask BSS, byte AdLib control versus halfword timer-port objects, and every fixed-frame critical-section return. |
| [Timer clients](../src/game/timedos.c), [Ultrasound parser](../src/audio/ultracfg.c) | Keep actual client record layout and callback publication/order; parser globals, environment string and original pointer ownership remain intact. Neither implies that the separate clock/DMA/keyboard candidates qualify. |
| [CRT clock](../src/runtime/rtclock.c), [register blocks](../src/runtime/dosregs.h) | DOS time initializes AH only; retain raw unspecified input-field loads at the foreign boundary, then read fully produced outputs. Block28 bytes, ECX8/EDX12; normal centiseconds0..8639999 and single-midnight adjustment. Preserve both volatile start reads. |
| [Common initialization](../src/runtime/rtcommon.c) | Retain unconditional growth-quantum publication, the exact hosted-result check and native CODE endpoint lock ordering. |
| [C entry](../src/runtime/rtcmain.c) | Keep literal __CMain spelling, actual stackavail/CommonInit clobbers, both request loads, modulo32 alignment and null-allocation marker address formation. EBP restores ESP; a returning exit must reach the native epilogue. Startup remains separate/opaque. |
| [Debugger entry](../src/runtime/rtdebug.c) | Far-pointer offset/selector extraction is C. Keep the WVIDEO marker and balanced breakpoint stack protocol together; the flag's original one-byte DATA is pinned in place. |
| [Abort](../src/runtime/rtabort.c) | A returning indirect hook falls into terminate; explicit C helper call produces that fallthrough. Fatal status is int and the helper changes EAX/EDX. Terminate restores EDX. Original relocated callback DATA stays in remaining_runtime SECTION26; message CONST is pinned. |
| [DOS file wrappers](../src/runtime/rtdfile.c) | Official int handles/int* output/unsigned status; initialized command union produces AH. Keep carry-consuming error conversion atomic with INT. Open preserves its conditional nullable DWORD store and native upper-word behavior; no mode/handle guards. |
| [Double-vector math](../src/math/vector.c) | Ordinary compiler inlining and grouped real rotation temporaries reproduce the complete native module; preserve x87 operation order, aliases and discarded errno calls. |

## Remaining authored boundaries

Counts below are instruction bytes per applicable release, not restored C. Exact source/declaration/CODE/range pins remain in the registry; runtime audits additionally retain NASM instruction/data totals. Detailed failed replacement ideas are in [attempts](C-RESTORATION-ATTEMPTS.md).

| Unit(s) | Authored bytes | Boundary |
| --- | ---: | --- |
| `dpmi` | 7 | Native selector/far-pointer store; donor header pragmas are not C credit. |
| `hclose`, `qread` | 6 each | INT/carry representation; C now generates the service byte. |
| `lseek` | 22 | DOS setup, result-half stores and carry. |
| `itoa`, `ltoa` | 6 each | DIV and quotient/remainder output store; CODE alphabet37 bytes is data. |
| `chdir`, `unlink` | 6 each | DOS interrupt/carry; initialized C command bytes remain separate. |
| `getch`, `getche` | 2 each | INT21; update-only placement gets no retail credit. |
| `qwrite` | 29 | Append-seek packing, write interrupt/carry and true private secondary outputs. |
| `access` | 26 | Carry/attribute-dependent synthesized error and packed result. |
| `gusrec` | 17 | PUSHF16/CLI, real setup/semaphore phase, POPF16; ESP -2/+2 with fixed frame. |
| `guspause` | 11 | Six-byte multiply plus five FLAGS bytes; real extent32x221=7072. |
| `rtifile` | 5 | Two raw link stores preserve returning-fatal NULL paths; old pure-C credit was withdrawn. |
| `rtsegr` | 12 | Six native selector reads; counts literal encodings as assembly, not compiler output. |
| `rtdrive` | 20 | DEC/seeds, interrupt/AX phases and distinct void-function clears. |
| `rtintdos` | 45 | Ordered raw register loads, INT21, output stores and carry; blocks may alias. |
| `rtcmain` | 2 | SUB ESP,EAX from pinned MALLOC.H __doalloca; truthful ESP effect and EBP restoration. |
| `rtdfile` | 33 | BX partial transfers, XCHG, INT/carry CALLs, commit CLC and conditional raw store. |
| `rtdebug` | 13 | Breakpoint message pushes/INT3/marker jump and returning stack cleanup; marker6 bytes is data. |
| `rtcommon` | 33 | Relocated immediate range subtraction, native register packing and DPMI lock/carry boundary. |
| `rtenable` | 1 | STI only; preserve native direction flag and delayed interrupt recognition through RET. |
| `gustimer` | 92 | Four20-byte FLAGS/semaphore/handler handoffs and six2-byte POPF16 restores. |
| `gusirq` | 4 | Two DS-to-ES copies; compiler interrupt ABI supplies saved context and IRETD. |
| [rtchip](../src/runtime/rtchip.c) | 17 | Cached x87 FDIV diagnostic, reading the actual compiler-allocated operand frame. |
| [Substring search](../src/runtime/rtsearch.c) | 17 | Sequential comparison stops on a short suffix's NUL; no full-pattern C span is assumed. |
| [MACT utilities](../src/game/mactutil.c) | 31 | Fault-preserving signed division and four indirect callback ABI handoffs. |
| [MACT fixed math](../src/math/mactmath.c) | 180 | Wrapped absolute, rounded product, faulting ratio and the two-stage root from preserved headers. |
| [Buffered write](../src/runtime/rtfwrite.c) | 28 | Overlap-preserving forward copy and native flag-merge/division scheduling. |
| [Pentium timing](../src/game/penttime.c) | 20 | Paired x87 conversion/store handoff through the actual calibration frame. |
| [Keyboard utility](../src/game/keyboard.c) | 19 | Raw scan-pointer loads and comparison CALL preserve the native lookup109 continuation. |

Raw boundaries must preserve known returning/faulting continuations. A nullable machine store is not permission to dereference NULL in C. Paired stack operations require balanced paths and proof that no C stack access uses a stale ESP. Private getters are valid only after their actual initialized producer and while every consumed bit remains intact. Changed source requires re-auditing the complete context, not just refreshing hashes.
