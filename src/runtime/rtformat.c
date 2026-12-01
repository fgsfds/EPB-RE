/* Complete pinned CRT CODE section; no authored instructions. */
#include "crtstrm.h"
extern int edi_int(int);
#pragma aux edi_int = parm [edi] value [edi] modify exact [];
typedef struct FormatContext { Stream *stream; unsigned char reserved[12]; unsigned count; } FormatContext;
typedef char FormatContextSizeCheck[sizeof(FormatContext)==20?1:-1];
extern int write_character(int, Stream *);
#pragma aux write_character modify exact [eax edx];
extern void allocate_stream_buffer(Stream *);
#pragma aux allocate_stream_buffer modify exact [eax];
extern int flush_buffered_stream(Stream *);
#pragma aux flush_buffered_stream modify exact [eax];
extern int format_core(Stream *, const char *, void *, void (*)(FormatContext *, int));
#pragma aux format_core modify exact [eax ebx ecx edx];
extern unsigned char cl_byte(unsigned char);
#pragma aux cl_byte = parm [cl] value [cl] modify exact [];
extern unsigned char ch_byte(unsigned char);
#pragma aux ch_byte = parm [ch] value [ch] modify exact [];
extern unsigned char al_byte(unsigned char);
#pragma aux al_byte = parm [al] value [al] modify exact [];
extern unsigned char ah_byte(unsigned char);
#pragma aux ah_byte = parm [ah] value [ah] modify exact [];
extern unsigned char bl_byte(unsigned char);
#pragma aux bl_byte = parm [bl] value [bl] modify exact [];
void emit_file(FormatContext *output, int character) {
    write_character(character,output->stream);
    ++output->count;
}
int stream_format(Stream *stream, const char *format, void *arguments) {
    unsigned saved = stream->flags.word & 0x30;
    int temporary_buffering, status;
    unsigned char flags;
    stream->flags.bytes[0] &= 0xcf;
    if (!stream->buffer) allocate_stream_buffer(stream);
    flags = cl_byte(stream->flags.bytes[1]);
    temporary_buffering = 0;
    if (flags & 4) {
        unsigned char masked = ch_byte(flags & 0xfa);
        unsigned char combined = al_byte(masked);
        combined = al_byte(combined | 1);
        temporary_buffering = edi_int(1);
        stream->flags.bytes[1] = combined;
    }
    status = format_core(stream,format,arguments,emit_file);
    if (temporary_buffering) {
        unsigned char masked = ah_byte(stream->flags.bytes[1] & 0xfa);
        unsigned char combined = bl_byte(masked);
        combined = bl_byte(combined | 4);
        stream->flags.bytes[1] = combined;
        flush_buffered_stream(stream);
    }
    if (stream->flags.bytes[0] & 32) status = -1;
    stream->flags.word |= saved;
    return status;
}
