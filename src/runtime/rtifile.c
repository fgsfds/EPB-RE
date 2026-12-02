/* Complete native CRT stream initialization CODE, reconstructed from EPB.
 * The pinned 520-byte iob object is 20 packed 26-byte records. At startup its
 * first five flags words are 1,2,2,3,2 and record 5 is the zero sentinel.
 * Setting record 2 flag byte 1 to (old & 0xf8)|4 preserves that sentinel.
 * The supported initialization domain retains a zero sentinel within this
 * actual array; no table extension or unchecked arbitrary-input claim is made.
 *
 * Each allocator returns a valid, aligned eight-byte link or NULL. On a double
 * allocation failure the native fatal helper normally terminates; a handled
 * debugger may return, and the original then attempts NULL stores. That faulting
 * continuation is outside the native valid-storage domain. Keep the actual
 * ordinary CALL and fallthrough: do not invent a noreturn promise or recovery.
 *
 * Every AH/DL selector consumes a defined byte, and ECX consumes the actual
 * initialized cursor. These ABI-only declarations contain no instructions.
 * The volatile masked store retains both native flag publications. The bottom
 * test and publication order preserve the complete original 119-byte section.
 */
#include "crtfile.h"
extern BufferedStream iob[20];
extern StreamLink *open_streams,*closed_streams;
extern const char message[];
extern void *near_alloc(unsigned),*heap_alloc(unsigned);
#pragma aux near_alloc modify exact [eax];
#pragma aux heap_alloc modify exact [eax];
extern void fatal_runtime_error(const char *,int);
#pragma aux fatal_runtime_error modify exact [eax edx];
extern unsigned char ah_flags(unsigned char),dl_flags(unsigned char);
#pragma aux ah_flags = parm [ah] value [ah] modify exact [];
#pragma aux dl_flags = parm [dl] value [dl] modify exact [];
extern BufferedStream *ecx_stream(BufferedStream *);
#pragma aux ecx_stream = parm [ecx] value [ecx] modify exact [];
void initialize_streams(void){
 unsigned char f=ah_flags(iob[2].state.flags.bytes[1]);
 unsigned char g;
 BufferedStream *cursor;
 StreamLink *link,*previous;
 f=ah_flags(f&0xf8);g=dl_flags(f);
 *(volatile unsigned char *)&iob[2].state.flags.bytes[1]=f;
 g=dl_flags(g|4);
 cursor=ecx_stream(iob);
 iob[2].state.flags.bytes[1]=g;
 goto test_stream;
next_stream: {
  link=near_alloc(sizeof(StreamLink));
  if(!link){
   link=heap_alloc(sizeof(StreamLink));
   if(!link)fatal_runtime_error(message,1);
  }
  previous=open_streams;
  link->stream=&cursor->state;
  open_streams=link;
  ++cursor;
  link->next=previous;
 }
test_stream:
 if(cursor->state.flags.word)goto next_stream;
 closed_streams=0;
}
