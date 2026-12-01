/* Complete pinned CRT CODE section; no authored instructions. */
char *copy_bounded(char *out, const char *in, unsigned length) {
    char *start = out;
    char byte;
    goto check;
copy_next:
    byte = *in;
    if (!byte) goto zero_fill;
    ++in; --length; *out++ = byte;
check:
    if (length) goto copy_next;
zero_fill:
    while (length) { --length; *out++ = 0; }
    return start;
}
