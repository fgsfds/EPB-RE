# Unresolved C restoration attempts

## CRT decimal parsing (`runtime_stream_byte`, `runtime_stream_char`)

Watcom 10.5 (`1b97a68f...`), `/4r /s /os /bt=dos`: forcing loaded table bytes and promoted sign values through register identities reached 109 bytes, but MOVZX replaces the original AND at +7. Explicit full-register masks then match the first loop, but defined union-based sign widening adds an ENTER/stack slot at +3 (128 bytes total). Three distinct probes are preserved in `work/round3/`; no production registration or coverage credit. Next useful hypothesis: isolate sign widening in a register-only operation with a provably initialized full-width value, without keeping a union addressable across control flow.

## Update sound-sprite scan (395 instruction bytes)

Three Watcom 10.5 `/4r /s /ot /bt=dos` probes are preserved in `work/round4/`. Ordinary C emits 345 bytes with EBX as the loop counter. Register-only identities improve this to 363; an explicitly initialized ECX counter and defined 16-bit velocity operations reach 397 versus 395. The first mismatch is now +0x22: the compiler copies ECX to ESI before loading the sprite tile, while the original loads AX first. The complete candidate remains scratch-only with no coverage credit. Next useful hypothesis: load the tile into a named 16-bit value before establishing the saved sprite ID, then inspect the next mismatch; do not repeat the broad allocation matrix.

## Exit dispatcher (59 instruction bytes)

The registration half is exact C; the dispatcher remains assembly. The initial `/4r /s /or /bt=dos` candidate adds a two-byte count copy from EBX to EAX before the sentinel check. Forcing both comparisons through the EBX identity worsens register pressure and introduces an ECX save. Full candidate/provenance remains in `work/round4/`; next useful hypothesis is a register-state loop with a proved initial count and no addressable cross-loop local beyond the callback slot.
