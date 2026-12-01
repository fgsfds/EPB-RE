/* Complete pinned CRT CODE section; no authored instructions. */
extern void *fill_memory(void *, int, unsigned);
#pragma aux fill_memory modify exact [eax ebx edx];
extern const unsigned char bit_masks[8];
extern unsigned char dl_byte(unsigned char);
#pragma aux dl_byte = parm [dl] value [dl] modify exact [];
extern unsigned char dh_byte(unsigned char);
#pragma aux dh_byte = parm [dh] value [dh] modify exact [];
extern int eax_int(int);
#pragma aux eax_int = parm [eax] value [eax] modify exact [];
void build_character_set(unsigned char *bits, const unsigned char *text) {
    unsigned char byte;
    int index;
    unsigned char mask, value;
    fill_memory(bits,0,32);
    goto check;
next:
    index = eax_int((int)byte >> 3);
    byte = dl_byte(byte & 7);
    mask = dl_byte(bit_masks[byte]);
    value = dh_byte(bits[index]);
    bits[index] = dh_byte(value | mask);
    ++text;
check:
    byte = dl_byte(*text);
    if (byte) goto next;
}
