/* Complete pinned CRT CODE section; no authored instructions. */
extern unsigned char cl_byte(unsigned char);
#pragma aux cl_byte = parm [cl] value [cl] modify exact [];
extern unsigned char ch_byte(unsigned char);
#pragma aux ch_byte = parm [ch] value [ch] modify exact [];
extern int ebx_int(int);
#pragma aux ebx_int = parm [ebx] value [ebx] modify exact [];
extern int eax_int(int);
#pragma aux eax_int = parm [eax] value [eax] modify exact [];
int compare_bounded(const char *left, const char *right, unsigned length) {
    for (;;) {
        unsigned char a, b;
        if (length == 0) return 0;
        a = cl_byte(*left); b = ch_byte(*right);
        if (a != b) return ebx_int(a) - eax_int(b);
        if (!*(const volatile char *)left) return 0;
        ++left; ++right; --length;
    }
}
