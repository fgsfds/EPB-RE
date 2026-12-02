/* Complete native CRT stream initialization CODE, reconstructed from EPB.
 * The pinned 520-byte iob object is 20 packed 26-byte records. At startup its
 * first five flags words are 1,2,2,3,2 and record 5 is the zero sentinel.
 * Setting record 2 flag byte 1 to (old & 0xf8)|4 preserves that sentinel.
 * The supported initialization domain retains a zero sentinel within this
 * actual array; no table extension or unchecked arbitrary-input claim is made.
 *
 * Each allocator returns a valid, aligned eight-byte link or NULL. On a double
 * allocation failure the native fatal helper normally terminates; a handled
 * debugger can return. Both nullable link-field writes are retained as explicit
 * authored machine stores. C passes the pointer value without dereferencing it,
 * so the original NULL-store/fault continuation remains at the foreign boundary.
 * Keep the ordinary fatal CALL and fallthrough; no noreturn promise or recovery.
 *
 * Every AH/DL selector consumes a defined byte, and ECX consumes the actual
 * initialized cursor. The EBX link follows each allocator result, including
 * NULL, and is preserved by the fatal helper. Both store helpers accept the
 * actual pointer value; neither dereferences it in a C expression. Only their
 * two MOV instructions (three plus two bytes) are authored. All other register
 * selectors contain no instructions and stay scoped to their checked producers.
 * The volatile masked store retains both native flag publications. The bottom
 * test and publication order preserve the complete original 119-byte section.
 * ECX comes from iob, advances by one actual 26-byte record and is preserved by
 * allocators, fatal and both store helpers. Current-link reads follow the EBX
 * assignment from either allocation path; previous-list EAX is loaded before the
 * first store and remains intact until the next-link store. Native register
 * and source/declaration/code/range audits pin this complete context.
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
extern void link_stream(StreamLink *,Stream *),link_next(StreamLink *,StreamLink *);
#pragma aux link_stream = "mov [ebx+4],ecx" parm [ebx][ecx] modify exact [];
#pragma aux link_next = "mov [ebx],eax" parm [ebx][eax] modify exact [];
extern StreamLink *ebx_link(StreamLink *),*current_link(void);
#pragma aux ebx_link = parm [ebx] value [ebx] modify exact [];
#pragma aux current_link = value [ebx] modify exact [];
extern BufferedStream *current_cursor(void);
#pragma aux current_cursor = value [ecx] modify exact [];
void initialize_streams(void){
 unsigned char f=ah_flags(iob[2].state.flags.bytes[1]);
 unsigned char g;

 StreamLink *link,*previous;
 f=ah_flags(f&0xf8);g=dl_flags(f);
 *(volatile unsigned char *)&iob[2].state.flags.bytes[1]=f;
 g=dl_flags(g|4);
 ecx_stream(iob);
 iob[2].state.flags.bytes[1]=g;
 goto test_stream;
next_stream: {
  link=near_alloc(sizeof(StreamLink));
  ebx_link(link);
  if(!link){
   link=heap_alloc(sizeof(StreamLink));
   ebx_link(link);
   if(!link)fatal_runtime_error(message,1);
  }
  previous=open_streams;
  link_stream(current_link(),&current_cursor()->state);
  open_streams=current_link();
  ecx_stream(current_cursor()+1);
  link_next(current_link(),previous);
 }
test_stream:
 if(current_cursor()->state.flags.word)goto next_stream;
 closed_streams=0;
}
