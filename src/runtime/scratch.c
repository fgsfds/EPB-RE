/* Exact EPB CRT replacement; compiled with pinned Watcom. */
extern unsigned scratch_a, scratch_b; unsigned *get_a(void) { return &scratch_a; } unsigned *get_b(void) { return &scratch_b; }
