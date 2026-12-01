# Unresolved C restoration attempts

## CRT decimal parsing (`runtime_stream_byte`, `runtime_stream_char`)

Watcom 10.5 (`1b97a68f...`), `/4r /s /os /bt=dos`: forcing loaded table bytes and promoted sign values through register identities reached 109 bytes, but MOVZX replaces the original AND at +7. Explicit full-register masks then match the first loop, but defined union-based sign widening adds an ENTER/stack slot at +3 (128 bytes total). Three distinct probes are preserved in `work/round3/`; no production registration or coverage credit. Next useful hypothesis: isolate sign widening in a register-only operation with a provably initialized full-width value, without keeping a union addressable across control flow.

## Update sound-sprite scan (395 instruction bytes)

Source/object/log/provenance variants are archived under `work/round5/variants/` with Watcom 10.5 `/4r /s /ot /bt=dos`. Capturing the tile and initialized sprite ID through one ABI operation fixes the load-order mismatch. Subsequent probes expose a substantive lifetime issue: a local owner can overwrite the ECX loop counter; a hidden EDX owner can be overwritten by the sound-flag load. The latter emits 396 bytes instead of 395 because MOV/TEST replaces the original memory CMP. Volatile flag access does not resolve it. Making both values ordinary C locals changes loop allocation and adds a frame (361 bytes). All remain scratch-only with no coverage credit. Next useful question is preserving owner/counter liveness while selecting the direct flag-memory comparison; do not treat the one-byte size gap as merely an encoding issue.

## Player-state sound dispatch (196 instruction bytes)

Watcom 10.5 `/4r /s /ot /bt=dos`: direct-call and common-call switches emit 158 bytes, pruning the no-sound tiles. Distinct truthful AX consumers still emit 186 bytes with the wrong first comparison (0xa46 rather than 0x7fd). Explicit ordered guards emit 221 bytes with redundant comparisons. Variants are archived in `work/player-sound/variants/` and `work/player-arms/variants/`; no coverage credit. Next question: recover the original comparison-tree construction without artificial side effects or redundant guards.

## Sprite drawing wrapper (164 instruction bytes)

Watcom 10.5 `/4r /s /ot /bt=dos`: ordinary C matches the size but reads the flag in AH too early and allocates the angle to EAX. Volatile stack-backed shade and flag inputs retain the native stores; an ECX angle identity still schedules sign extension too early (164 bytes). Separate branch-local ECX identities emit 161 bytes and swap the saved x/y registers at +7. Three variants are archived in `work/draw-sprite/variants/`. Next question: enforce real input lifetimes and angle-call ABI without adding an addressable temporary. No production registration or coverage credit.

## Interrupt enable (2 instruction bytes)

The pure `_enable` intrinsic emits STI, CLD, RET (3 bytes) rather than STI, RET under `/4r /s /or /bt=dos`. `_disable` matches and is registered separately. Preserve `work/machine-leaves/variants/` evidence; next question is whether a documented compiler mode permits the original direction-flag contract. Do not hide a handwritten STI in C and count it as restored C.
