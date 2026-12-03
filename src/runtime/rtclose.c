/* Complete pinned CRT CODE section; no authored instructions. */
#include "crtfile.h"
extern unsigned ebx_word(unsigned);
#pragma aux ebx_word = parm [ebx] value [ebx] modify exact [];
extern char *esi_pointer(char *);
#pragma aux esi_pointer = parm [esi] value [esi] modify exact [];
extern int edi_int(int);
#pragma aux edi_int = parm [edi] value [edi] modify exact [];
extern unsigned char ah_byte(unsigned char);
#pragma aux ah_byte = parm [ah] value [ah] modify exact [];
extern StreamLink *open_streams;
extern void release_stream(Stream *);
#pragma aux release_stream modify exact [eax];
extern int process_id(void);
#pragma aux process_id modify exact [eax];
extern int flush_buffered_stream(Stream *);
#pragma aux flush_buffered_stream modify exact [eax];
extern long stream_position(Stream *);
#pragma aux stream_position modify exact [eax];
extern long seek_descriptor(int, long, int);
#pragma aux seek_descriptor modify exact [eax ebx edx];
extern int close_descriptor(int);
#pragma aux close_descriptor modify exact [eax];
extern void free_buffer(void *);
#pragma aux free_buffer modify exact [eax];
extern int remove_file(const char *);
#pragma aux remove_file modify exact [eax];
int shutdown_stream_record(Stream *, int);
#pragma aux shutdown_stream_record modify exact [eax edx];
int close_stream_record(Stream *, int);
#pragma aux close_stream_record modify exact [eax edx];
int close_file(Stream *stream) {
    StreamLink *link = open_streams;
    for (;;) {
        if (!link) return -1;
        if (link->stream == stream) break;
        link = link->next;
    }
    return shutdown_stream_record(stream,1);
}
int shutdown_stream_record(Stream *stream, int close_handle) {
    int result = close_stream_record(stream,close_handle);
    release_stream(stream);
    return result;
}
char hex_digit(unsigned value) {
    value += '0';
    if ((int)value > '9') value += 'a'-'9'-1;
    return (char)value;
}
void temporary_name(char *name, int number) {
    unsigned pid;
    char *cursor, *begin;
    number = edi_int(number);
    pid = ebx_word((unsigned)process_id());
    cursor = name + 4;
    *(volatile char *)name = 't';
    begin = esi_pointer(name);
    do {
        char digit = hex_digit(pid & 15);
        *cursor = (char)digit;
        --cursor;
        pid >>= 4;
    } while (cursor != begin);
    name[5] = '_';
    name[6] = (char)hex_digit((number >> 4) & 15);
    name[7] = (char)hex_digit(number & 15);
    name[8] = '.'; name[9] = 't'; name[10] = 'm'; name[11] = 'p'; name[12] = 0;
}
int close_stream_record(Stream *stream, int close_handle) {
    int status;
    long position;
    char name[13];
    unsigned char flags;
    if (stream->flags.word == 0) return -1;
    flags = ah_byte(stream->flags.bytes[1]);
    status = 0;
    if (flags & 16) status = flush_buffered_stream(stream);
    position = stream_position(stream);
    if (position != -1) {
        int descriptor = stream->descriptor;
        seek_descriptor(descriptor,position,0);
    }
    if (close_handle) status |= close_descriptor(stream->descriptor);
    if (stream->flags.bytes[0] & 8) { free_buffer(stream->buffer); stream->buffer = 0; }
    if (stream->flags.bytes[1] & 8) {
        /* Offset25 is the temporary-file tag in the complete 26-byte record. */
        temporary_name(name,((BufferedStream *)stream)->tiny[1]);
        remove_file(name);
    }
    return status;
}
