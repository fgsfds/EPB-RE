/* Complete historical CRT CODE section, compiled from C. */
extern unsigned random_seed;
unsigned *seed_address(void) { return &random_seed; }
extern unsigned *get_seed(void);
#pragma aux get_seed "seed_address_" modify exact [eax];
int random_number(void) {
    unsigned *seed = get_seed();
    if (seed) return ((*seed = *seed * 0x41c64e6dU + 0x3039U) >> 16) & 0x7fffU;
    return 0;
}
void seed_random(unsigned value) { unsigned *seed = get_seed(); if (seed) *seed = value; }
