# Unresolved C restoration attempts

## CRT decimal parsing (`runtime_stream_byte`, `runtime_stream_char`)

Watcom 10.5 (`1b97a68f...`), `/4r /s /os /bt=dos`: forcing loaded table bytes and promoted sign values through register identities reached 109 bytes, but MOVZX replaces the original AND at +7. Explicit full-register masks then match the first loop, but defined union-based sign widening adds an ENTER/stack slot at +3 (128 bytes total). Three distinct probes are preserved in `work/round3/`; no production registration or coverage credit. Next useful hypothesis: isolate sign widening in a register-only operation with a provably initialized full-width value, without keeping a union addressable across control flow.

## Update sound-sprite scan (395 instruction bytes)

Source/object/log/provenance variants are archived under `work/round5/variants/` with Watcom 10.5 `/4r /s /ot /bt=dos`. Capturing the tile and initialized sprite ID through one ABI operation fixes the load-order mismatch. Subsequent probes expose a substantive lifetime issue: a local owner can overwrite the ECX loop counter; a hidden EDX owner can be overwritten by the sound-flag load. The latter emits 396 bytes instead of 395 because MOV/TEST replaces the original memory CMP. Volatile flag access does not resolve it. Making both values ordinary C locals changes loop allocation and adds a frame (361 bytes). All remain scratch-only with no coverage credit. Next useful question is preserving owner/counter liveness while selecting the direct flag-memory comparison; do not treat the one-byte size gap as merely an encoding issue.

## Player-state sound dispatch (196 instruction bytes)

The ordinary direct-call switch and a common-call variant both emit 158 bytes under `/4r /s /ot /bt=dos`, pruning the explicit no-sound tiles. A truthful no-instruction AX tile consumer retains them but changes the decision-tree grouping (186 bytes). Complete variants are archived in `work/player-sound/variants/`. Next useful hypothesis: keep the three no-sound source arms distinct until decision-tree construction rather than combining them into one target block. No production registration or coverage credit.
