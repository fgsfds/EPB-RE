/* Complete pinned CRT buffer allocation. The incoming Stream is the first
 * member of a full 26-byte record, from the static iob array or allocfp.
 * This extension must not be used as an invented prefix/array stride.
 * Fallback publication retains native capacity/flag/buffer ordering.
 * Register selectors contain no authored instructions.
 */
#include "crtstrm.h"
#pragma pack(1)
typedef struct BufferedStream {
    Stream prefix;
    unsigned capacity;
    unsigned char shortbuf[2];
} BufferedStream;
#pragma pack()
typedef char BufferedStreamWidthCheck[sizeof(BufferedStream)==26?1:-1];
extern void __chktty(Stream *);
#pragma aux __chktty modify exact [eax];
extern void *malloc(unsigned);
#pragma aux malloc modify exact [eax];
extern unsigned char cl_byte(unsigned char),ch_byte(unsigned char);
#pragma aux cl_byte = parm [cl] value [cl] modify exact [];
#pragma aux ch_byte = parm [ch] value [ch] modify exact [];
extern unsigned char *eax_ptr(unsigned char *);
#pragma aux eax_ptr = parm [eax] value [eax] modify exact [];

void __ioalloc(Stream *stream) {
    unsigned char flags;
    unsigned char *buffer;
    __chktty(stream);
    if (!((BufferedStream *)stream)->capacity) {
        if (stream->flags.bytes[1]&2) ((BufferedStream *)stream)->capacity=134;
        else if (stream->flags.bytes[1]&4) ((BufferedStream *)stream)->capacity=1;
        else ((BufferedStream *)stream)->capacity=4096;
    }
    stream->buffer=malloc(((BufferedStream *)stream)->capacity);
    if (!stream->buffer) {
        flags=cl_byte(stream->flags.bytes[1]);
        ((volatile BufferedStream *)stream)->capacity=1;
        flags=cl_byte(flags&0xf8);
        buffer=eax_ptr(((BufferedStream *)stream)->shortbuf);
        stream->flags.bytes[1]=flags;
        flags=ch_byte(flags);
        ((volatile Stream *)stream)->buffer=buffer;
        stream->flags.bytes[1]=ch_byte(flags|4);
    } else stream->flags.bytes[0]|=8;
    buffer=eax_ptr(stream->buffer);
    stream->buffered=0;
    stream->next=buffer;
}
