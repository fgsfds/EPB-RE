/* Complete pinned CRT CODE section; no authored instructions. */
#include "crtfile.h"
extern unsigned char *ebx_pointer(unsigned char *);
#pragma aux ebx_pointer = parm [ebx] value [ebx] modify exact [];
extern unsigned char *edx_pointer(unsigned char *);
#pragma aux edx_pointer = parm [edx] value [edx] modify exact [];
extern void store_errno(int);
#pragma aux store_errno modify exact [eax];
extern void allocate_stream_buffer(Stream *);
#pragma aux allocate_stream_buffer modify exact [eax];
extern unsigned flush_selected(unsigned);
#pragma aux flush_selected modify exact [eax];
extern int read_echo(void);
#pragma aux read_echo modify exact [eax];
extern long read_descriptor(int, void *, unsigned);
#pragma aux read_descriptor modify exact [eax ebx edx];
extern unsigned char al_byte(unsigned char);
#pragma aux al_byte = parm [al] value [al] modify exact [];
extern unsigned char bl_byte(unsigned char);
#pragma aux bl_byte = parm [bl] value [bl] modify exact [];
extern unsigned char cl_byte(unsigned char);
#pragma aux cl_byte = parm [cl] value [cl] modify exact [];
extern unsigned char ah_byte(unsigned char);
#pragma aux ah_byte = parm [ah] value [ah] modify exact [];
extern unsigned char dh_byte(unsigned char);
#pragma aux dh_byte = parm [dh] value [dh] modify exact [];
extern unsigned char bh_byte(unsigned char);
#pragma aux bh_byte = parm [bh] value [bh] modify exact [];
extern unsigned eax_word(unsigned);
#pragma aux eax_word = parm [eax] value [eax] modify exact [];
extern unsigned esi_word(unsigned);
#pragma aux esi_word = parm [esi] value [esi] modify exact [];
int refill_character(Stream *);
#pragma aux refill_character modify exact [eax];
unsigned fill_stream_buffer(Stream *);
#pragma aux fill_stream_buffer modify exact [eax];
int read_stream_character(Stream *stream) {
    int character;
    if (!(stream->flags.bytes[0] & 1)) {
        unsigned char flags;
        store_errno(4);
        flags = bl_byte(stream->flags.bytes[0] | 32);
        character = -1;
        stream->flags.bytes[0] = flags;
    } else {
        --stream->buffered;
        if ((int)stream->buffered < 0) character = refill_character(stream);
        else {
            unsigned char *cursor = ebx_pointer(stream->next);
            character = al_byte(*cursor);
            ++cursor;
            stream->next = cursor;
        }
    }
    if (!(stream->flags.bytes[0] & 64)) {
        if (character == 13) {
            --stream->buffered;
            if ((int)stream->buffered < 0) character = refill_character(stream);
            else {
            unsigned char *cursor = ebx_pointer(stream->next);
            character = al_byte(*cursor);
            ++cursor;
            stream->next = cursor;
        }
        }
        if (character == 26) {
            unsigned char flags = cl_byte(stream->flags.bytes[0] | 16);
            character = -1;
            stream->flags.bytes[0] = flags;
        }
    }
    return character;
}
int refill_character(Stream *stream) {
    if (!fill_stream_buffer(stream)) return -1;
    --stream->buffered;
    ++stream->next;
    return al_byte(stream->next[-1]);
}
unsigned fill_stream_buffer(Stream *stream) {
    unsigned mode, observed;
    unsigned char flags;
    if (!stream->buffer) allocate_stream_buffer(stream);
    flags = ah_byte(stream->flags.bytes[1]);
    if ((flags & 32) && (flags & 6)) flush_selected(0x2000);
    stream->next = edx_pointer(stream->buffer);
    flags = dh_byte(stream->flags.bytes[0]);
    mode = eax_word(stream->flags.word);
    flags = dh_byte(flags & 0xfb);
    mode = eax_word(mode & 0x2400);
    stream->flags.bytes[0] = flags;
    if (mode == 0x2400 && stream->descriptor == 0) {
        int character;
        stream->buffered = 0;
        character = read_echo();
        if (character != -1) { *stream->next = (unsigned char)character; stream->buffered = 1; }
    } else {
        unsigned count = (stream->flags.bytes[1] & 4) ? 1 : ((BufferedStream *)stream)->capacity;
        stream->buffered = (unsigned)read_descriptor(stream->descriptor,stream->next,count);
    }
    observed = esi_word(stream->buffered);
    if ((int)observed <= 0) {
        if (observed == 0) stream->flags.bytes[0] |= 16;
        else {
            unsigned char flags = bh_byte(stream->flags.bytes[0]);
            *(volatile unsigned *)&stream->buffered = 0;
            stream->flags.bytes[0] = bh_byte(flags | 32);
        }
    }
    return stream->buffered;
}
