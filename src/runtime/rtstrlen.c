/* Complete pinned CRT CODE section; no authored instructions. */
extern unsigned strlen(const char *text);
#pragma intrinsic(strlen);
unsigned wrap_strlen(const char *text) { return strlen(text); }
