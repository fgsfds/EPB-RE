/* Complete pinned CRT CODE section; no authored instructions. */
#include "crtstrm.h"
extern unsigned edx_word(unsigned);
#pragma aux edx_word = parm [edx] value [edx] modify exact [];
extern unsigned edi_word(unsigned);
#pragma aux edi_word = parm [edi] value [edi] modify exact [];
extern unsigned char *eax_buffer(unsigned char *);
#pragma aux eax_buffer = parm [eax] value [eax] modify exact [];
extern int flush_buffered_stream(Stream *);
#pragma aux flush_buffered_stream modify exact [eax];
extern void store_errno(int);
#pragma aux store_errno modify exact [eax];
extern long seek_descriptor(int, long, int);
#pragma aux seek_descriptor modify exact [eax ebx edx];
extern long tell_descriptor(int);
#pragma aux tell_descriptor modify exact [eax];
int update_buffer(long, Stream *);
#pragma aux update_buffer modify exact [eax];
int update_buffer(long offset, Stream *stream) {
    stream->flags.bytes[0] &= 0xef;
    if (offset <= (long)stream->buffered && offset >= (long)((unsigned)stream->buffer - (unsigned)stream->next)) {
        stream->next = (unsigned char *)((unsigned)stream->next + (unsigned)offset);
        stream->buffered -= (unsigned)offset;
        return 0;
    }
    { unsigned char *buffer = eax_buffer(stream->buffer);
      stream->buffered = 0;
      stream->next = buffer; }
    return 1;
}
int stream_seek(Stream *stream, long offset, int origin) {
    if (stream->flags.bytes[0] & 6) {
        if (stream->flags.bytes[1] & 16) {
            if (flush_buffered_stream(stream)) {
                if (origin == 0 && offset < 0) store_errno(9);
                return -1;
            }
        } else {
            if (origin == 1) offset = (long)((unsigned)offset - stream->buffered);
            { unsigned char *buffer = eax_buffer(stream->buffer);
              stream->buffered = 0;
              stream->next = buffer; }
        }
        stream->flags.bytes[0] &= 0xeb;
        if (seek_descriptor(stream->descriptor,offset,origin) == -1) return -1;
    } else {
        switch (origin) {
        case 1: {
            unsigned old_count = stream->buffered;
            if (update_buffer(offset,stream)) {
                long physical_offset = (long)((unsigned)offset - old_count);
                if (seek_descriptor(stream->descriptor,physical_offset,origin) == -1) return -1;
            }
            break;
        }
        case 0: {
            long position = tell_descriptor(stream->descriptor);
            unsigned count = edx_word(stream->buffered);
            unsigned target = edi_word((unsigned)offset);
            long relative;
            position = (long)((unsigned)position - count);
            relative = (long)edi_word(target - (unsigned)position);
            if (update_buffer(relative,stream))
                if (seek_descriptor(stream->descriptor,offset,origin) == -1) return -1;
            break;
        }
        case 2:
            stream->next = stream->buffer;
            stream->flags.bytes[0] &= 0xef;
            stream->buffered = 0;
            if (seek_descriptor(stream->descriptor,offset,origin) == -1) return -1;
            break;
        default:
            store_errno(9); return -1;
        }
    }
    return 0;
}
