# Unresolved C restoration attempts

## CRT decimal parsing (`runtime_stream_byte`, `runtime_stream_char`)

Watcom 10.5 (`1b97a68f...`), `/4r /s /os /bt=dos`: forcing loaded table bytes and promoted sign values through register identities reached 109 bytes, but MOVZX replaces the original AND at +7. Explicit full-register masks then match the first loop, but defined union-based sign widening adds an ENTER/stack slot at +3 (128 bytes total). Three distinct probes are preserved in `work/round3/`; no production registration or coverage credit. Next useful hypothesis: isolate sign widening in a register-only operation with a provably initialized full-width value, without keeping a union addressable across control flow.
