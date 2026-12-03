/* Complete pinned CRT CODE section; no authored instructions. */
#include "scanctx.h"
extern unsigned char bl_byte(unsigned char);
#pragma aux bl_byte = parm [bl] value [bl] modify exact [];
extern int scan_core(ScanContext *, const char *, void *);
#pragma aux scan_core modify exact [eax ebx edx];
int read_string(ScanContext *source) {
    int character = *source->input.text;
    if (character) { ++source->input.text; return character; }
    source->flags[0] = bl_byte(source->flags[0] | 2);
    return -1;
}
void unread_string(int character, ScanContext *source) { source->input.text = (const unsigned char *)((unsigned)source->input.text - 1U); }
int scan_string_arguments(const unsigned char *, const char *, void *);
#pragma aux scan_string_arguments modify exact [eax ebx edx];
int scan_string_arguments(const unsigned char *text, const char *format, void *arguments) {
    ScanContext source;
    source.read = read_string;
    source.unread = unread_string;
    source.input.text = text;
    return scan_core(&source,format,arguments);
}
int scan_string(const unsigned char *, const char *, ...);
#pragma aux scan_string parm caller [] modify exact [eax];
int scan_string(const unsigned char *text, const char *format, ...) {
    char *arguments = (char *)(&format + 1);
    return scan_string_arguments(text,format,&arguments);
}
