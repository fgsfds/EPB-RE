/* Complete pinned binary64 special-value formatter; compiler-generated code. */
/* Pinned little-endian IEEE binary64 representation. Word accesses avoid
 * pointer aliasing and never evaluate the fraction as an integer cast. */
typedef union DoubleWords { double value; unsigned short words[4]; } DoubleWords;
typedef char DoubleWordsWidthCheck[sizeof(DoubleWords) == 8 ? 1 : -1];
typedef char HalfWordWidthCheck[sizeof(unsigned short) == 2 ? 1 : -1];
typedef char WordWidthCheck[sizeof(unsigned) == 4 && sizeof(unsigned long) == 4 ? 1 : -1];
extern char *strcpy(char *, const char *);
#pragma intrinsic(strcpy);
extern char *eax_pointer(char *);
#pragma aux eax_pointer = parm [eax] value [eax] modify exact [];
extern unsigned short dx_half(unsigned short);
#pragma aux dx_half = parm [dx] value [dx] modify exact [];
extern unsigned short bx_half(unsigned short);
#pragma aux bx_half = parm [bx] value [bx] modify exact [];
extern unsigned ebx_word(unsigned);
#pragma aux ebx_word = parm [ebx] value [ebx] modify exact [];
extern unsigned edx_word(unsigned);
#pragma aux edx_word = parm [edx] value [edx] modify exact [];
extern unsigned short ax_half(unsigned short);
#pragma aux ax_half = parm [ax] value [ax] modify exact [];
extern unsigned eax_word(unsigned);
#pragma aux eax_word = parm [eax] value [eax] modify exact [];
/* Original all-stack arguments: eight input bytes, then the output pointer;
 * the callee removes twelve bytes and preserves all GP registers but EAX. */
int emit_special(double, char *);
#pragma aux emit_special parm [] modify exact [eax];
int emit_special(double input, char *output) {
    DoubleWords bits;
    unsigned fraction;
    int status;
    bits.value = input;
    if (eax_word(ax_half(bits.words[3] & 0x7ff0)) == 0x7ff0) {
        /* Splitting 0x8000 into 0xff00 & 0x80ff preserves the native
         * low-byte clear, destination setup and high-byte mask order. */
        unsigned short sign_word = dx_half(bits.words[3] & 0xff00);
        char *destination = eax_pointer(output);
        unsigned long sign;
        unsigned first, second;
        sign_word = dx_half(sign_word & 0x80ff);
        /* Materialize the full unsigned sign after destination selection. */
        sign = (unsigned long)sign_word;
        if (sign) { destination = output+1; *output = '-'; }
        first = ebx_word(bits.words[1]);
        second = edx_word(bits.words[0]);
        first = ebx_word(first | second);
        second = edx_word(bits.words[2]);
        second = edx_word(second | first);
        first = ebx_word(bx_half(bits.words[3] & 15));
        fraction = second | first;
        /* Literal bytes are validated against the retained original CONST. */
        if (!fraction) strcpy(destination,"inf");
        else strcpy(destination,"nan");
        status = (int)eax_word(1);
    } else status = (int)eax_word(0);
    return status;
}
