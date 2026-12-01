/* Complete pinned CRT CODE section; no authored instructions. */
extern char *ecx_entry(char *);
#pragma aux ecx_entry = parm [ecx] value [ecx] modify exact [];
extern char **environment;
extern unsigned strlen(const char *);
#pragma intrinsic(strlen);
extern int compare_folded_bounded(const char *, const char *, unsigned);
#pragma aux compare_folded_bounded modify exact [eax ebx edx];
extern int eax_int(int);
#pragma aux eax_int = parm [eax] value [eax] modify exact [];
extern unsigned eax_word(unsigned);
#pragma aux eax_word = parm [eax] value [eax] modify exact [];
char *environment_value(const char *name) {
    char **cursor = environment;
    unsigned length;
    char *entry;
    if (!cursor || !name) return 0;
    length = strlen(name);
    goto check;
next:
    {
        if (!compare_folded_bounded(entry,name,length) && eax_int((unsigned char)entry[length]) == '=') {
            unsigned offset = eax_word(length + 1);
            return entry + offset;
        }
        ++cursor;
    }
check:
    entry = ecx_entry(*cursor);
    if (entry) goto next;
    return 0;
}
