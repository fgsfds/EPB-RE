/* Buffered positions use unsigned arithmetic to retain 32-bit wraparound. */
typedef struct {
    unsigned char *next;
    unsigned buffered;
    void *buffer;
    unsigned char flags[4];
    int descriptor;
} Stream;

extern unsigned tell_descriptor(int);
#pragma aux tell_descriptor modify exact [eax];
extern void flush_buffer(Stream *);
#pragma aux flush_buffer modify exact [eax];
unsigned stream_position(Stream *);
#pragma aux stream_position modify exact [eax];

unsigned stream_position(Stream *stream)
{
    unsigned position = tell_descriptor(stream->descriptor);
    if (position != ~0U) {
        if ((stream->flags[0] & 128) && (stream->flags[1] & 16))
            flush_buffer(stream);
        if (stream->buffered) {
            if (stream->flags[1] & 16)
                return position + stream->buffered;
            position -= stream->buffered;
        }
    }
    return position;
}
