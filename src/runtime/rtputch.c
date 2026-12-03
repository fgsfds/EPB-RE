/* Complete pinned CRT CODE section; no authored instructions. */
#include "crtfile.h"
extern void store_errno(int);
#pragma aux store_errno modify exact [eax];
extern void allocate_stream_buffer(BufferedStream *);
#pragma aux allocate_stream_buffer modify exact [eax];
extern int flush_buffered_stream(Stream *);
#pragma aux flush_buffered_stream modify exact [eax];
int write_character(int character, BufferedStream *stream) {
    unsigned flush_flags;
    if (!(stream->state.flags.bytes[0] & 2)) {
        store_errno(4); stream->state.flags.bytes[0] |= 32; return -1;
    }
    if (!stream->state.buffer) allocate_stream_buffer(stream);
    flush_flags = 0x400;
    if (character == 10) {
        flush_flags = 0x600;
        if (!(stream->state.flags.bytes[0] & 64)) {
            stream->state.flags.bytes[1] |= 16;
            *stream->state.next = 13;
            ++stream->state.next;
            ++stream->state.buffered;
            if (stream->state.buffered == stream->capacity && flush_buffered_stream(&stream->state)) return -1;
        }
    }
    stream->state.flags.bytes[1] |= 16;
    *stream->state.next = (unsigned char)character;
    ++stream->state.next;
    ++stream->state.buffered;
    if ((stream->state.flags.word & flush_flags) || stream->state.buffered == stream->capacity)
        if (flush_buffered_stream(&stream->state)) return -1;
    return (unsigned char)character;
}
