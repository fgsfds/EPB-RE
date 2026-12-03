/* Complete pinned CRT CODE section; no authored instructions. */
extern unsigned char cl_byte(unsigned char);
#pragma aux cl_byte = parm [cl] value [cl] modify exact [];
extern unsigned char ch_byte(unsigned char);
#pragma aux ch_byte = parm [ch] value [ch] modify exact [];
typedef union Mode { unsigned word; unsigned char bytes[4]; } Mode;
extern Mode *eax_mode(Mode *);
#pragma aux eax_mode = parm [eax] value [eax] modify exact [];
extern unsigned ebx_word(unsigned);
#pragma aux ebx_word = parm [ebx] value [ebx] modify exact [];
extern unsigned edx_word(unsigned);
#pragma aux edx_word = parm [edx] value [edx] modify exact [];
extern unsigned descriptor_count;
extern Mode *descriptor_modes;
extern int is_terminal(int);
#pragma aux is_terminal modify exact [eax];
unsigned descriptor_mode(unsigned descriptor) {
    if (descriptor >= descriptor_count) return 0;
    if ((int)descriptor <= 5) {
        Mode *initial = eax_mode(&descriptor_modes[descriptor]);
        unsigned char flags = cl_byte(initial->bytes[1]);
        if (!(flags & 64)) {
            initial->bytes[1] = ch_byte(flags | 64);
            if (is_terminal((int)descriptor)) descriptor_modes[descriptor].bytes[1] |= 32;
        }
    }
    return descriptor_modes[descriptor].word;
}
void set_descriptor_mode(unsigned descriptor, unsigned mode) {
    unsigned offset;
    Mode *table;
    mode = ebx_word(mode | 0x4000);
    offset = edx_word(descriptor);
    table = eax_mode(descriptor_modes);
    offset = edx_word(offset << 2);
    *(unsigned *)((unsigned char *)table + offset) = mode;
}
