/* Exact EPB CRT replacement; compiled with pinned Watcom. */
unsigned absolute(unsigned x) { if ((int)x < 0) x = 0U-x; return x; }
