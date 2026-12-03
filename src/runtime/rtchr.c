/* Complete pinned CRT CODE section; no authored instructions. */
char *find_character(const char *text, int character) {
    unsigned char wanted = (unsigned char)character;
    for (;;) {
        if (wanted == (unsigned char)*text) return (char *)text;
        if (!*text++) return 0;
    }
}
