/* Complete pinned CRT CODE section; no authored instructions. */
extern void * memcpy(void *out, const void *in, unsigned length);
#pragma intrinsic(memcpy);
void * wrap_memcpy(void *out, const void *in, unsigned length) { return memcpy(out,in,length); }
