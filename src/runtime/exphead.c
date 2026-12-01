/* Numeric formatter helpers for the pinned flat 32-bit Watcom ABI. */
/* The width formatter helper argument is passed in EBX on entry.
 * Exact verification also checks that nothing overwrites EBX before capture. */
extern int entry_width(void);
#pragma aux entry_width = value [ebx] modify exact [];
extern int in_eax(int);
#pragma aux in_eax = parm [eax] value [eax] modify exact [];
extern int in_ebx(int);
#pragma aux in_ebx = parm [ebx] value [ebx] modify exact [];
extern int in_edx(int);
#pragma aux in_edx = parm [edx] value [edx] modify exact [];
extern char *pointer_edi(char *);
#pragma aux pointer_edi = parm [edi] value [edi] modify exact [];
extern char byte_cl(char);
#pragma aux byte_cl = parm [cl] value [cl] modify exact [];
extern unsigned conversion_control;
void set_conversion_control(unsigned control) { conversion_control = control; }

int write_exponent(char *, int, int, int);
#pragma aux write_exponent parm [eax] [edx] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx];
int write_exponent(char *out, int exponent, int width, int capacity)
{
    int magnitude = exponent;
    int volatile available;
    int divisor, digits, needed;
    char sign;
    out = pointer_edi(out);
    available = capacity;
    width = in_eax(entry_width());
    if (exponent < 0) { sign = byte_cl('-'); magnitude = (int)(0U - (unsigned)magnitude); }
    else sign = byte_cl('+');
    divisor = in_ebx(100); digits = in_edx(3);
    if (magnitude < divisor) {
        divisor = in_ebx(10); digits = in_edx(2);
        if (magnitude < divisor) { digits = in_edx(1); divisor = in_ebx(digits); }
    }
    if (width == 0) { width = 2; if (digits == 3) width = digits; }
    needed = (int)((unsigned)width + 1U);
    if (needed <= available) {
        if (digits <= width) {
            *out = sign;
            for (;;) {
                ++out;
                if (width <= digits) break;
                --width;
                *out = '0';
            }
            do {
                *out = (char)(magnitude / divisor + '0');
                magnitude %= divisor;
                { int numerator = in_eax(divisor);
                  int quotient = in_eax(numerator / in_ebx(10));
                  ++out;
                  divisor = in_ebx(quotient); }
            } while (divisor != 0);
        } else needed = digits + 1;
    }
    return needed;
}

