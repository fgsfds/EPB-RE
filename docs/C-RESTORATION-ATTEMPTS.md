# Unresolved C restoration attempts

## CRT decimal parsing (`runtime_stream_byte`, `runtime_stream_char`)

Watcom 10.5 (`1b97a68f...`), Fate's existing `atoi.c`, `/4r /s /os /bt=dos` emits 87 bytes versus EPB's 109. First meaningful mismatch: a direct memory `test` replaces EPB's byte load, byte mask and full-register mask. `/or` also expands multiplication into LEA/add rather than the expected IMUL. Next probe: constrain the table-result byte and promoted sign through truthful register identities, preserving upper-bit validity. Scratch evidence: `work/bootstrap-c/`; no production registration and no coverage credit.
