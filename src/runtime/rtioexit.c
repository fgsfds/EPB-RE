/* Complete pinned CRT CODE section; no authored instructions. */
#include "crtfile.h"
extern BufferedStream standard_streams[];
extern StreamLink *open_streams;
extern void purge_streams(void);
#pragma aux purge_streams modify exact [eax];
extern void shutdown_stream(Stream *, int);
#pragma aux shutdown_stream modify exact [eax edx];
extern unsigned eax_word(unsigned);
#pragma aux eax_word = parm [eax] value [eax] modify exact [];
extern unsigned edx_word(unsigned);
#pragma aux edx_word = parm [edx] value [edx] modify exact [];
extern unsigned esi_word(unsigned);
#pragma aux esi_word = parm [esi] value [esi] modify exact [];
extern unsigned ebx_word(unsigned);
#pragma aux ebx_word = parm [ebx] value [ebx] modify exact [];
extern StreamLink *ecx_link(StreamLink *);
#pragma aux ecx_link = parm [ecx] value [ecx] modify exact [];
static int close_streams(unsigned);
void exit_streams(void) { close_streams(0); purge_streams(); }
int close_user_streams(void) { return close_streams(5); }
static int close_streams(unsigned first) {
    unsigned original = edx_word(first);
    unsigned offset = eax_word(first << 2);
    unsigned lower, count;
    StreamLink *link;
    offset = eax_word(offset - original);
    offset = eax_word(offset << 2);
    offset = eax_word(offset + original);
    offset = eax_word(offset + offset);
    lower = esi_word((unsigned)standard_streams);
    count = ebx_word(0);
    lower = esi_word(lower + offset);
    link = open_streams;
    goto check;
next:
    {
        StreamLink *next = ecx_link(link->next);
        Stream *stream = link->stream;
        int close_descriptor = 1;
        if (stream->flags.bytes[1] & 64) goto close;
        if (stream->flags.bytes[1] & 8) goto close;
        if ((unsigned)stream < lower) goto skip;
        if ((unsigned)stream >= (unsigned)standard_streams + 130U) goto close;
        close_descriptor = 0;
close:
        shutdown_stream(stream,close_descriptor);
        ++count;
skip:
        link = next;
    }
check:
    if (link) goto next;
    return (int)count;
}
