/* Complete pinned CRT CODE section; no authored instructions. */
extern void build_character_set(unsigned char *, const unsigned char *);
#pragma aux build_character_set modify exact [eax edx];
extern const unsigned char bit_masks[8];
extern unsigned char al_byte(unsigned char);
#pragma aux al_byte = parm [al] value [al] modify exact [];
extern int edx_int(int);
#pragma aux edx_int = parm [edx] value [edx] modify exact [];
extern int eax_int(int);
#pragma aux eax_int = parm [eax] value [eax] modify exact [];
char *find_any(const unsigned char *text, const unsigned char *accept) {
    unsigned char bits[32], byte;
    int index, word, mask, mask_index;
    build_character_set(bits,accept);
    goto check;
next:
    index = edx_int(byte) >> 3;
    word = edx_int(bits[index]);
    byte = al_byte(byte & 7);
    mask_index = eax_int(byte);
    mask = eax_int(al_byte(bit_masks[mask_index]));
    if (word & mask) return (char *)text;
    ++text;
check:
    byte = al_byte(*text);
    if (byte) goto next;
    return 0;
}
