/* Complete pinned CRT CODE section; no authored instructions. */
#include "crtstrm.h"
extern StreamLink *open_streams;
extern int flush_stream(Stream *);
#pragma aux flush_stream modify exact [eax];
unsigned flush_selected(unsigned);
#pragma aux flush_selected modify exact [eax];
unsigned flush_all(void) { return flush_selected(~0U); }
unsigned flush_selected(unsigned mask) {
    StreamLink *link;
    unsigned count = 0;
    for (link = open_streams; link; link = link->next) {
        if (link->stream->flags.word & mask) {
            ++count;
            if (link->stream->flags.bytes[1] & 16) flush_stream(link->stream);
        }
    }
    return count;
}
