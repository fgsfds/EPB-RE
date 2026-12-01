/* Complete pinned CRT CODE section; no authored instructions. */
extern unsigned current_buffer(void);
#pragma aux current_buffer = value [ebx] modify exact [];
extern unsigned ebx_word(unsigned);
#pragma aux ebx_word = parm [ebx] value [ebx] modify exact [];
extern unsigned edi_word(unsigned);
#pragma aux edi_word = parm [edi] value [edi] modify exact [];
extern void *eax_buffer(void *);
#pragma aux eax_buffer = parm [eax] value [eax] modify exact [];
#include "crtstrm.h"
extern long write_descriptor(int, const void *, unsigned);
#pragma aux write_descriptor modify exact [eax ebx edx];
extern void store_errno(int);
#pragma aux store_errno modify exact [eax];
extern long seek_descriptor(int, long, int);
#pragma aux seek_descriptor modify exact [eax ebx edx];
int flush_buffered_stream(Stream *stream)
{
    int status = 0;
    if (stream->flags.bytes[1] & 16) {
        stream->flags.bytes[1] &= 0xef;
        if (stream->flags.bytes[0] & 2) {
            unsigned buffer = ebx_word((unsigned)stream->buffer);
            if (buffer) {
                unsigned cursor = edi_word(current_buffer());
                unsigned remaining = stream->buffered;
                while (remaining && status == 0) {
                    long written = write_descriptor(stream->descriptor, (const void *)cursor, remaining);
                    if (written == -1) {
                        stream->flags.bytes[0] |= 32;
                        status = -1;
                    } else if (written == 0) {
                        store_errno(12);
                        stream->flags.bytes[0] |= 32;
                        status = -1;
                    }
                    cursor += (unsigned)written;
                    remaining -= (unsigned)written;
                }
            }
        }
    } else if (stream->buffer) {
        stream->flags.bytes[0] &= 0xef;
        if (!(stream->flags.bytes[1] & 32)) {
            long result = (long)stream->buffered;
            if (result) result = seek_descriptor(stream->descriptor, (long)(0U-(unsigned)result), 1);
            if (result == -1) { stream->flags.bytes[0] |= 32; status = -1; }
        }
    }
    {
        unsigned char *buffer = eax_buffer(stream->buffer);
        stream->buffered = 0;
        stream->next = buffer;
    }
    return status;
}
