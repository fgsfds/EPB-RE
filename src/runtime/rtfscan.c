/* Complete pinned CRT CODE section; no authored instructions. */
#include "scanctx.h"
extern int current_character(void);
#pragma aux current_character = value [ebx] modify exact [];
extern unsigned char *ebx_buffer(unsigned char *);
#pragma aux ebx_buffer = parm [ebx] value [ebx] modify exact [];
extern int ebx_int(int);
#pragma aux ebx_int = parm [ebx] value [ebx] modify exact [];
extern int scan_core(ScanContext *, const char *, void *);
#pragma aux scan_core modify exact [eax ebx edx];
extern int read_character(Stream *);
#pragma aux read_character modify exact [eax];
extern int push_back_character(int, Stream *);
#pragma aux push_back_character modify exact [eax edx];
int read_file(ScanContext *source) {
    Stream *stream = source->input.stream;
    int character, peek;
    if ((int)stream->buffered <= 0) goto slow;
    if (stream->flags.bytes[0] & 4) goto slow;
    peek = ebx_int(*ebx_buffer(stream->next));
    if (peek == 13) goto slow;
    if (peek != 26) goto fast;
slow:
    character = read_character(source->input.stream);
    goto done;
fast:
    --stream->buffered;
    character = *source->input.stream->next++;
done:
    character = ebx_int(character);
    if (character == -1) source->flags[0] |= 2;
    return current_character();
}
void unread_file(int character, ScanContext *source) { push_back_character(character,source->input.stream); }
int scan_file_arguments(Stream *, const char *, void *);
#pragma aux scan_file_arguments modify exact [eax ebx edx];
int scan_file_arguments(Stream *stream, const char *format, void *arguments) {
    ScanContext source;
    source.read = read_file;
    source.unread = unread_file;
    source.input.stream = stream;
    return scan_core(&source,format,arguments);
}
int scan_file(Stream *, const char *, ...);
#pragma aux scan_file parm caller [] modify exact [eax];
int scan_file(Stream *stream, const char *format, ...) {
    char *arguments = (char *)(&format + 1);
    return scan_file_arguments(stream,format,&arguments);
}
