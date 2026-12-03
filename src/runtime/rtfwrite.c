/* Complete CRT fwrite CODE; original helpers and stream storage remain.
 * Valid CRT streams use the packed26-byte BufferedStream record, a live buffer
 * with capacity/cursor/count inside its allocation, and a readable input span
 * for the nonzero modulo32 size*count. Zero products access no input bytes.
 * Allocation/flush/character/descriptor helpers keep their native returning
 * error paths and register contracts. Arithmetic cursors after failed direct
 * writes use unsigned addresses/counts, preserving native -1 wrap without
 * forming a before-object C pointer; the error bit then ends the loop.
 *
 * copy_forward keeps the native DWORD-then-byte forward transfer, including
 * overlaps, source/destination faults, ES save/DS setup and EDI restoration.
 * DF is clear under the native CRT calling convention. Its22 bytes include
 * literal encodings for MOV EAX,DS and the alternate MOV CL,AL opcode.
 * No C memcpy nonoverlap assumption is imposed on the stream's input span.
 *
 * The4-byte prepare boundary merges the real saved/current flags in EBX and
 * initializes every EDX bit to zero. division_high consumes that initialized
 * register immediately; the only following instructions before DIV load EAX
 * and store EBX, leaving EDX intact. The2-byte DIV consumes the actual EDX:EAX
 * numerator and ECX item size. Nonzero product implies nonzero size; native
 * flag restoration precedes the divide. These6 bytes retain native scheduling.
 * current_remaining consumes the initialized EAX count from eax_word(remaining)
 * on the successful direct-write predicate, with no intervening EAX writer.
 * All register-only identities consume actual initialized C values; the
 * fixed CODE/source pins also freeze both private-register producer chains.
 */
#include "crtfile.h"
extern unsigned eax_word(unsigned);
#pragma aux eax_word = parm [eax] value [eax] modify exact [];
extern unsigned ecx_word(unsigned);
#pragma aux ecx_word = parm [ecx] value [ecx] modify exact [];
extern unsigned esi_word(unsigned);
#pragma aux esi_word = parm [esi] value [esi] modify exact [];
extern unsigned edx_word(unsigned);
#pragma aux edx_word = parm [edx] value [edx] modify exact [];
extern unsigned ebx_word(unsigned);
#pragma aux ebx_word = parm [ebx] value [ebx] modify exact [];
extern unsigned edi_word(unsigned);
#pragma aux edi_word = parm [edi] value [edi] modify exact [];
extern unsigned char *esi_pointer(unsigned char *);
#pragma aux esi_pointer = parm [esi] value [esi] modify exact [];
extern unsigned char *edx_pointer(unsigned char *);
#pragma aux edx_pointer = parm [edx] value [edx] modify exact [];
extern unsigned char bh_byte(unsigned char);
#pragma aux bh_byte = parm [bh] value [bh] modify exact [];
extern void store_errno(int);
#pragma aux store_errno modify exact [eax];
extern void allocate_stream_buffer(Stream *);
#pragma aux allocate_stream_buffer modify exact [eax];
extern long write_descriptor(int, const void *, unsigned);
#pragma aux write_descriptor modify exact [eax ebx edx];
extern int *errno_address(void);
#pragma aux errno_address modify exact [eax];
extern int flush_buffered_stream(Stream *);
#pragma aux flush_buffered_stream modify exact [eax];
extern int write_character(int, Stream *);
#pragma aux write_character modify exact [eax edx];
extern void copy_forward(void *,const void *,unsigned);
#pragma aux copy_forward = "push es" "db 0x8c,0xd8" "mov es,ax" "push edi" "mov eax,ecx" "shr ecx,2" "repne movsd" "db 0x8a,0xc8" "and cl,3" "repne movsb" "pop edi" "pop es" parm [edi] [esi] [ecx] modify exact [eax ecx esi];
extern unsigned char dl_byte(unsigned char);
#pragma aux dl_byte = parm [dl] value [dl] modify exact [];
extern unsigned char cl_byte(unsigned char);
#pragma aux cl_byte = parm [cl] value [cl] modify exact [];
extern unsigned char ch_byte(unsigned char);
#pragma aux ch_byte = parm [ch] value [ch] modify exact [];
extern unsigned char al_byte(unsigned char);
#pragma aux al_byte = parm [al] value [al] modify exact [];
extern unsigned char dh_byte(unsigned char);
#pragma aux dh_byte = parm [dh] value [dh] modify exact [];
extern unsigned char bl_byte(unsigned char);
#pragma aux bl_byte = parm [bl] value [bl] modify exact [];
extern unsigned current_remaining(void);
#pragma aux current_remaining = value [eax] modify exact [];
extern unsigned prepare_quotient(unsigned,unsigned);
#pragma aux prepare_quotient = "xor edx,edx" "or ebx,eax" parm nomemory [ebx] [eax] value [ebx] modify exact nomemory [ebx edx];
extern unsigned division_high(void);
#pragma aux division_high = value [edx] modify exact nomemory [];
extern unsigned divide_words(unsigned,unsigned,unsigned);
#pragma aux divide_words = "div ecx" parm nomemory [eax] [ecx] [edx] value [eax] modify exact nomemory [eax edx];
typedef struct BlockState { unsigned saved, written; } BlockState;
unsigned write_blocks(const void *input, unsigned size, unsigned count, Stream *stream) {
    unsigned total, saved;
    BlockState state;
    unsigned remaining;
    unsigned char flags;
    if (!(stream->flags.bytes[0] & 2)) {
        store_errno(4); *(volatile unsigned char *)&stream->flags.bytes[0] |= 32; return 0;
    }
    total = size * count;
    if (!total) return ebx_word(total);
    if (!stream->buffer) allocate_stream_buffer(stream);
    saved = eax_word(stream->flags.word);
    flags = dl_byte(stream->flags.bytes[0]);
    { unsigned zero = esi_word(0);
      saved = eax_word(saved & 0x30);
      flags = dl_byte(flags & 0xcf);
      state.written = zero;
      state.saved = saved; }
    stream->flags.bytes[0] = flags;
    if (flags & 64) {
        long amount;
        remaining = total;
        do {
            if (stream->buffered == 0 && eax_word(remaining) >= ((BufferedStream *)stream)->capacity) {
                unsigned remaining_now = current_remaining();
                unsigned length = remaining_now & ~511U;
                if (!length) length = remaining_now;
                amount = write_descriptor(stream->descriptor,input,length);
                if (amount == -1) goto write_error;
                if (amount != 0) goto advance;
                *errno_address() = 12;
write_error:
                stream->flags.word |= 32;
            } else {
                unsigned available = edx_word(((BufferedStream *)stream)->capacity);
                unsigned used = ebx_word(stream->buffered);
                unsigned left = ecx_word(remaining);
                unsigned length = edx_word(available - used);
                if (length > left) length = edx_word(left);
                copy_forward(stream->next,input,length);
                { unsigned buffered = edi_word(stream->buffered + length);
                  unsigned char mode = bh_byte(stream->flags.bytes[1]);
                  unsigned char *next;
                  *(volatile unsigned *)&stream->buffered = buffered;
                  mode = bh_byte(mode | 16);
                  next = esi_pointer(stream->next);
                  *(volatile unsigned char *)&stream->flags.bytes[1] = mode;
                  next = esi_pointer(next + length);
                  { unsigned buffered_now = eax_word(stream->buffered);
                    unsigned capacity = ebx_word(((BufferedStream *)stream)->capacity);
                    stream->next = next;
                    if (buffered_now == capacity || (stream->flags.bytes[1] & 4)) flush_buffered_stream(stream); }
                }
                amount = (long)length;
            }
advance:
            { unsigned next = ecx_word((unsigned)input);
              unsigned done = esi_word(state.written);
              remaining = edi_word(remaining);
              next = ecx_word(next + (unsigned)amount);
              done = esi_word(done + (unsigned)amount);
              input = (const void *)next;
              *(volatile unsigned *)&state.written = done;
            }
        } while ((remaining -= (unsigned)amount) != 0 && !(stream->flags.bytes[0] & 32));
    } else {
        int temporary;
        unsigned done;
        unsigned char mode = cl_byte(stream->flags.bytes[1]);
        temporary = (int)edi_word(0);
        if (mode & 4) {
            unsigned char masked = ch_byte(mode & 0xfa);
            unsigned char combined = al_byte(masked);
            combined = al_byte(combined | 1);
            temporary = (int)edi_word(1);
            stream->flags.bytes[1] = combined;
        }
        do {
            unsigned char *cursor = edx_pointer((unsigned char *)input);
            int character = *cursor;
            ++cursor;
            input = cursor;
            write_character(character,stream);
            if (stream->flags.bytes[0] & 0x30) break;
            done = ecx_word(state.written + 1U);
            state.written = done;
        } while (total != done);
        if (temporary) {
            unsigned char masked = dh_byte(stream->flags.bytes[1] & 0xfa);
            unsigned char combined = bl_byte(masked);
            combined = bl_byte(combined | 4);
            stream->flags.bytes[1] = combined;
            flush_buffered_stream(stream);
        }
    }
    if (stream->flags.bytes[0] & 32) state.written = edx_word(0);
    saved = eax_word(state.saved);
    { unsigned item_size = ecx_word(size);
      unsigned mode = ebx_word(stream->flags.word);
      unsigned bytes;
      unsigned high;
      mode = prepare_quotient(mode,saved);
      high = division_high();
      bytes = eax_word(state.written);
      stream->flags.word = mode;
      return divide_words(bytes,item_size,high); }

}
