/* Complete pinned CRT fputs CODE section; compiler-generated instructions. */
#include "crtfile.h"
/* EBX is initialized from the input stream before any getter. Both
 * character output and flush preserve it throughout this routine. */
extern BufferedStream *current_stream(void);
#pragma aux current_stream = value [ebx] modify exact [];
extern BufferedStream *ebx_stream(BufferedStream *);
#pragma aux ebx_stream = parm [ebx] value [ebx] modify exact [];
extern const char *ecx_text(const char *);
#pragma aux ecx_text = parm [ecx] value [ecx] modify exact [];
extern unsigned char dl_byte(unsigned char);
#pragma aux dl_byte = parm [dl] value [dl] modify exact [];
extern unsigned char dh_byte(unsigned char);
#pragma aux dh_byte = parm [dh] value [dh] modify exact [];
extern unsigned char al_byte(unsigned char);
#pragma aux al_byte = parm [al] value [al] modify exact [];
extern unsigned char ah_byte(unsigned char);
#pragma aux ah_byte = parm [ah] value [ah] modify exact [];
extern void allocate_stream_buffer(BufferedStream *);
#pragma aux allocate_stream_buffer modify exact [eax];
extern int write_character(int, BufferedStream *);
#pragma aux write_character modify exact [eax edx];
extern int flush_buffered_stream(Stream *);
#pragma aux flush_buffered_stream modify exact [eax];
int write_string(const char *text, BufferedStream *stream) {
    int temporary_buffering;
    const char *start;
    int status;
    unsigned char buffering_mode;
    text = ecx_text(text);
    ebx_stream(stream);
    if (!current_stream()->state.buffer) allocate_stream_buffer(current_stream());
    /* Retain the single native flag read through its buffering update. */
    buffering_mode = ah_byte(current_stream()->state.flags.bytes[1]);
    temporary_buffering = 0;
    if (buffering_mode & 4) {
        unsigned char flags = dl_byte(buffering_mode & 0xf9);
        current_stream()->state.flags.bytes[1] = dh_byte(flags | 2);
        temporary_buffering = 1;
    }
    start = text;
    status = 0;
    for (;;) {
        int character = (unsigned char)*text;
        if (!character) break;
        ++text;
        if (write_character(character, current_stream()) == -1) {status = -1;break;}
    }
    if (temporary_buffering) {
        unsigned char flags = al_byte(current_stream()->state.flags.bytes[1] & 0xf9);
        current_stream()->state.flags.bytes[1] = ah_byte(flags | 4);
        if (!status) status = flush_buffered_stream(&current_stream()->state);
    }
    /* Match the target 32-bit return representation without signed pointer
     * subtraction overflow for a string longer than INT_MAX. */
    if (!status) status = (int)((unsigned)text-(unsigned)start);
    return status;
}
