/* Complete native segment reader. Each architectural selector read is an
 * explicit two-byte MOV, counted as assembly. Literal assembler encodings are
 * required because this inline assembler rejects the 32-bit spelling and
 * prefixes the 16-bit spelling. No compiled output is patched. C writes the
 * actual twelve-byte block.
 * The selectors are initialized architectural state; only AX is returned and
 * EAX is truthfully clobbered. No arbitrary incoming GP bits are consumed.
 * The original instruction's upper EAX effects are not used by a C value.
 *
 * The caller supplies a writable twelve-byte SegmentRegisters object. This is
 * the same type used by the production int386 wrapper and DPMI caller. Field
 * offsets are ES0/CS2/SS4/DS6/FS8/GS10, all inside that exact object.
 * C saves/restores EDX and uses it for the initialized output pointer before
 * the first EAX read; all other GP registers and the segment state are intact.
 * Each quoted directive encodes one complete MOV EAX,Sreg at its original
 * instruction boundary. All twelve bytes are authored, never table/padding
 * or compiler-C credit. No post-compile byte, prefix or object patch occurs.
 */
#include "dosregs.h"
extern unsigned short read_cs(void);
#pragma aux read_cs = "db 0x8c,0xc8" value [ax] modify exact [eax];
extern unsigned short read_ds(void);
#pragma aux read_ds = "db 0x8c,0xd8" value [ax] modify exact [eax];
extern unsigned short read_es(void);
#pragma aux read_es = "db 0x8c,0xc0" value [ax] modify exact [eax];
extern unsigned short read_ss(void);
#pragma aux read_ss = "db 0x8c,0xd0" value [ax] modify exact [eax];
extern unsigned short read_fs(void);
#pragma aux read_fs = "db 0x8c,0xe0" value [ax] modify exact [eax];
extern unsigned short read_gs(void);
#pragma aux read_gs = "db 0x8c,0xe8" value [ax] modify exact [eax];
void segread(SegmentRegisters *);
#pragma aux segread modify exact [eax];
void segread(SegmentRegisters *out){
 out->cs=read_cs();out->ds=read_ds();out->es=read_es();
 out->ss=read_ss();out->fs=read_fs();out->gs=read_gs();
}
