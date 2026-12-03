/* Complete pinned CRT fread CODE section; compiler-generated instructions. */
#include "crtfile.h"
extern unsigned eax_word(unsigned);
#pragma aux eax_word = parm [eax] value [eax] modify exact [];
extern unsigned ebx_word(unsigned);
#pragma aux ebx_word = parm [ebx] value [ebx] modify exact [];
extern unsigned ecx_word(unsigned);
#pragma aux ecx_word = parm [ecx] value [ecx] modify exact [];
extern unsigned edx_word(unsigned);
#pragma aux edx_word = parm [edx] value [edx] modify exact [];
extern unsigned esi_word(unsigned);
#pragma aux esi_word = parm [esi] value [esi] modify exact [];
extern unsigned edi_word(unsigned);
#pragma aux edi_word = parm [edi] value [edi] modify exact [];
extern unsigned char dh_byte(unsigned char);
#pragma aux dh_byte = parm [dh] value [dh] modify exact [];
extern unsigned char dl_byte(unsigned char);
#pragma aux dl_byte = parm [dl] value [dl] modify exact [];
extern unsigned char cl_byte(unsigned char);
#pragma aux cl_byte = parm [cl] value [cl] modify exact [];
extern unsigned char *eax_pointer(unsigned char *);
#pragma aux eax_pointer = parm [eax] value [eax] modify exact [];
extern unsigned char *ecx_pointer(unsigned char *);
#pragma aux ecx_pointer = parm [ecx] value [ecx] modify exact [];
extern unsigned char *edx_pointer(unsigned char *);
#pragma aux edx_pointer = parm [edx] value [edx] modify exact [];
extern unsigned char *esi_pointer(unsigned char *);
#pragma aux esi_pointer = parm [esi] value [esi] modify exact [];
extern unsigned char *edi_pointer(unsigned char *);
#pragma aux edi_pointer = parm [edi] value [edi] modify exact [];
extern void store_errno(int);
#pragma aux store_errno modify exact [eax];
extern void allocate_stream_buffer(Stream *);
#pragma aux allocate_stream_buffer modify exact [eax];
extern long read_descriptor(int, void *, unsigned);
#pragma aux read_descriptor modify exact [eax ebx edx];
extern unsigned fill_stream_buffer(Stream *);
#pragma aux fill_stream_buffer modify exact [eax];
extern void *memcpy(void *, const void *, unsigned);
#pragma intrinsic(memcpy);
extern unsigned char al_byte(unsigned char);
#pragma aux al_byte = parm [al] value [al] modify exact [];
/* These getters consume initialized state in the frozen Watcom ABI.
 * EAX holds a stream pointer before AL is replaced by its input byte.
 * EDX holds the buffered amount, or the text output cursor.
 * EBX holds the direct-read length, or the text end address. */
extern unsigned current_character(void);
#pragma aux current_character = value [eax] modify exact [];
extern unsigned current_amount(void);
#pragma aux current_amount = value [edx] modify exact [];
extern unsigned current_length(void);
#pragma aux current_length = value [ebx] modify exact [];
extern unsigned char *current_output(void);
#pragma aux current_output = value [edx] modify exact [];
typedef struct ReadState { unsigned read, remaining; } ReadState;
unsigned read_blocks(void *output, unsigned size, unsigned count, Stream *stream) {
    unsigned total;
    volatile ReadState state;
    unsigned char flags;
    if (!(stream->flags.bytes[0] & 1)) {
        unsigned char mode;
        store_errno(4);
        mode = dh_byte(stream->flags.bytes[0] | 32);
        total = eax_word(0);
        stream->flags.bytes[0] = mode;
        return total;
    }
    total = size * count;
    if (!total) return ebx_word(total);
    if (!stream->buffer) allocate_stream_buffer(stream);
    { unsigned zero = esi_word(0);
      flags = dl_byte(stream->flags.bytes[0]);
      state.read = zero; }
    if (flags & 64) {
        state.remaining = total;
        for (;;) {
            if (edx_word(stream->buffered)) {
                unsigned amount = current_amount();
                unsigned left = ebx_word(state.remaining);
                unsigned char *destination;
                unsigned char *source;
                unsigned done;
                if (amount > left) amount = edx_word(left);
                destination = edi_pointer(output);
                { unsigned length = ecx_word(amount);
                  source = esi_pointer(stream->next);
                  done = ebx_word(state.read);
                  memcpy(destination,source,length); }
                { unsigned left = eax_word(state.remaining);
                  unsigned char *source = ecx_pointer(stream->next);
                  unsigned char *next = esi_pointer(destination + amount);
                  done += amount;
                  output = next;
                  state.read = done;
                  { unsigned buffered = edi_word(stream->buffered);
                    source += amount;
                    left -= amount;
                    buffered -= amount;
                    stream->next = source;
                    state.remaining = left;
                    stream->buffered = buffered; }
                }
            }
            { unsigned left = ecx_word(state.remaining);
              if (!left) break;
              if (left >= ((BufferedStream *)stream)->capacity || (stream->flags.bytes[1] & 4)) {
                  unsigned char *buffer;
                  unsigned char mode;
                  long amount;
                  *(volatile unsigned *)&stream->buffered = 0;
                  /* EBX stays live through its conditional byte mask. */
                  ebx_word(state.remaining);
                  buffer = eax_pointer(stream->buffer);
                  mode = cl_byte(stream->flags.bytes[1]);
                  stream->next = buffer;
                  if (!(mode & 4) && current_length() > 512U) ebx_word(current_length() & ~511U);
                  { unsigned char *destination = edx_pointer(output);
                    amount = read_descriptor(stream->descriptor,destination,current_length()); }
                  if (amount == -1) { stream->flags.bytes[0] |= 32; break; }
                  if (amount == 0) { stream->flags.bytes[0] |= 16; break; }
                  { unsigned char *cursor = edx_pointer(output);
                    unsigned left = ebx_word(state.remaining);
                    unsigned done = ecx_word(state.read);
                    cursor += (unsigned)amount;
                    left -= (unsigned)amount;
                    done = ecx_word(done + (unsigned)amount);
                    output = cursor;
                    state.remaining = left;
                    state.read = done; }
              } else if (!fill_stream_buffer(stream)) break;
            }
        }
    } else {
        /* fill_stream_buffer preserves EBX and EDX. Neither register is
         * repurposed in this text loop before the cursor/end comparison. */
        edx_pointer(output);
        ebx_word(total + (unsigned)current_output());
        do {
            unsigned char *source;
            unsigned buffered;
            if (!stream->buffered && !fill_stream_buffer(stream)) break;
            buffered = ecx_word(stream->buffered);
            source = eax_pointer(stream->next);
            buffered = ecx_word(buffered - 1U);
            { unsigned char *next = esi_pointer(source + 1);
              stream->buffered = buffered;
              stream->next = next; }
            /* The pointer initializes the upper EAX bits before AL changes. */
            al_byte(*source);
            if (eax_word(current_character() & 255U) == 13) {
                if (!stream->buffered && !fill_stream_buffer(stream)) break;
                buffered = edi_word(stream->buffered);
                source = eax_pointer(stream->next);
                buffered = edi_word(buffered - 1U);
                { unsigned char *next = esi_pointer(source + 1);
                  stream->buffered = buffered;
                  stream->next = next; }
                al_byte(*source);
                eax_word(current_character() & 255U);
            }
            if (current_character() == 26) { stream->flags.bytes[0] |= 16; break; }
            { unsigned char *destination = current_output();
              unsigned char character = al_byte((unsigned char)current_character());
              *destination = character; }
            { unsigned done = eax_word(state.read);
              done = eax_word(done + 1U);
              edx_pointer(current_output() + 1);
              state.read = done; }
        } while ((unsigned)current_output() != current_length());
    }
    /* A nonzero wrapped product above implies size is nonzero. */
    { unsigned bytes = eax_word(state.read);
      unsigned item_size = esi_word(size);
      return bytes / item_size; }
}
