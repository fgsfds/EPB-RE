# Unresolved C restoration attempts

## CRT decimal parsing (`runtime_stream_byte`, `runtime_stream_char`)

Watcom 10.5 (`1b97a68f...`), `/4r /s /os /bt=dos`: forcing loaded table bytes and promoted sign values through register identities reached 109 bytes, but MOVZX replaces the original AND at +7. Explicit full-register masks then match the first loop, but defined union-based sign widening adds an ENTER/stack slot at +3 (128 bytes total). Three distinct probes are preserved in `work/round3/`; no production registration or coverage credit. Next useful hypothesis: isolate sign widening in a register-only operation with a provably initialized full-width value, without keeping a union addressable across control flow.

## Retail sprite-trigger dispatch

The ordinary switch with `/4r /s /os /bt=dos` produces 108 bytes with a sparse compiler table, versus the original 84 instruction bytes and 12 trailing alignment bytes. The update's seven-case switch matches all 58 instruction bytes and is integrated, retaining its separate six alignment bytes as assembly. Retail adds two handler-call cases; time optimization (`/4r` and `/3r` with `/ot`) selects the correct comparison tree but produces 90 bytes: it duplicates the success return before the handler-call block. Next useful hypothesis is an explicit common post-switch success block, preserving one success return after the call. Full table/fixup evidence is in `work/game-trigger/`; retail receives no coverage credit.
