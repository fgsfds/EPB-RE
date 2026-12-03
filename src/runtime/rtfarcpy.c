/* Complete pinned CRT CODE section; no authored instructions. */
extern void __far *_fmemcpy(void __far *, const void __far *, unsigned);
#pragma intrinsic(_fmemcpy);
void __far *copy_far(void __far *out, const void __far *in, unsigned length) {
    return _fmemcpy(out,in,length);
}
