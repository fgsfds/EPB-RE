/* Complete pinned CRT CODE section; no authored instructions. */
extern char * strcat(char *out, const char *in);
#pragma intrinsic(strcat);
char * wrap_strcat(char *out, const char *in) { return strcat(out,in); }
