typedef struct Format {
    unsigned char prefix[20];
    unsigned char flags;
    unsigned char conversion;
} Format;
extern unsigned in_edx(unsigned);
#pragma aux in_edx = parm [edx] value [edx] modify exact [];
extern unsigned in_ebx(unsigned);
#pragma aux in_ebx = parm [ebx] value [ebx] modify exact [];
void trim_fraction(char *text, const Format *format)
{
    char *tail;
    unsigned conversion;
    unsigned char c;
    union { unsigned whole; unsigned char bytes[4]; } flags;
    /* Keep the full word initialized before updating its low byte. */
    flags.whole = (unsigned)format;
    flags.bytes[0] = format->flags;
    flags.bytes[0] &= 1U;
    flags.whole &= 255U;
    if (flags.whole != 0) return;
    /* Retain the full mask result; no instruction is authored here. */
    flags.whole = in_edx(flags.whole);
    while (*text != 0) {
        unsigned ch = in_edx((unsigned char)*text);
        if (ch == 'e' || ch == 'E') break;
        ++text;
    }
    tail = text;
    conversion = format->conversion;
    --text;
    if (conversion == 'G' || conversion == 'g') {
        while (in_ebx((unsigned char)*text) == '0') --text;
    }
    if (in_ebx((unsigned char)*text) != '.') ++text;
    do {
        c = *tail++;
        *text++ = c;
    } while (c != 0);
}
