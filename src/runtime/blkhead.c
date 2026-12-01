/* Exact EPB CRT replacement; compiled with pinned Watcom. */
unsigned block_header(unsigned *p) { return (p[-1] & ~1U)-4U; }
