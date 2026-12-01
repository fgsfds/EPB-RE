/* Complete pinned CRT CODE section; no authored instructions. */
extern unsigned char byte_bl(unsigned char);
#pragma aux byte_bl = parm [bl] value [bl] modify exact [];
extern unsigned char byte_cl(unsigned char);
#pragma aux byte_cl = parm [cl] value [cl] modify exact [];
#include "crtstrm.h"
extern int is_terminal(int);
#pragma aux is_terminal modify exact [eax];
void detect_terminal(Stream *stream) {
    if (!(stream->flags.bytes[1] & 32) && is_terminal(stream->descriptor)) {
        unsigned char flags = byte_bl(stream->flags.bytes[1]);
        flags = byte_bl(flags | 32);
        stream->flags.bytes[1] = flags;
        if (!(flags & 7)) stream->flags.bytes[1] = byte_cl(flags | 2);
    }
}
