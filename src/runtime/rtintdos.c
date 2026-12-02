#include "dosregs.h"
/* Complete pinned intdos CODE, reconstructed from the original object.
 * The 45-byte raw_intdos body is explicitly authored assembly, not C credit.
 * It balances its two temporary stack words internally and restores EBP.
 * All six input register words are fetched before any output store, retaining
 * in-place/overlapping block behavior. Six output words are written before C
 * reads them; SBB captures the actual interrupt carry as zero or UINT_MAX.
 * MOV/POP between INT and SBB preserve flags. The output block is 28 bytes;
 * the raw core writes offsets 0..23 and C publishes cflag at 24..27.
 *
 * The core is a foreign raw-register boundary: native callers such as clock
 * initialize only AH for a service that ignores other inputs. C must not load
 * those uninitialized register fields merely to stage the interrupt. This
 * boundary loads their native representations without C value evaluation.
 * Successful DOS operations must provide the same valid selectors/buffers as
 * the original; no mask, seed, pointer guard or failure recovery is added.
 *
 * The real carry is copied EAX to EDX; the EBX result load leaves EAX intact.
 * current_eax therefore consumes that initialized SBB result, before EAX is
 * reused for error translation. All result bits are native raw outputs; no
 * unspecified high-bit zero assumption is used. _dosretax preserves all GP
 * except EAX: its nonzero path saves EBX/EDX and the accepted errno stores use
 * EAX only. C keeps out in saved EBP across the core and translation call.
 * Both paths reload out->x.eax after translation; the checked signed-word
 * interpretation is shared with the accepted int386 wrappers. The return is
 * not _dosretax's status, and native cflag remains 0 or UINT_MAX, not 0/1.
 */
extern unsigned raw_intdos(Registers *,Registers *);
#pragma aux raw_intdos = "push ebp" "push edx" \
 "mov eax,[edi]" "mov ebx,[edi+4]" "mov ecx,[edi+8]" \
 "mov edx,[edi+12]" "mov esi,[edi+16]" "mov edi,[edi+20]" \
 "clc" "int 21h" "mov ebp,edi" "pop edi" \
 "mov [edi],eax" "mov [edi+4],ebx" "mov [edi+8],ecx" \
 "mov [edi+12],edx" "mov [edi+16],esi" "mov [edi+20],ebp" \
 "sbb eax,eax" "pop ebp" \
 parm [edi][edx] value [eax] modify exact [eax ebx ecx edx esi edi];
extern unsigned ebx_value(unsigned);
#pragma aux ebx_value = parm [ebx] value [ebx] modify exact [];
extern unsigned edx_value(unsigned);
#pragma aux edx_value = parm [edx] value [edx] modify exact [];
extern unsigned current_eax(void);
#pragma aux current_eax = value [eax] modify exact [];
extern unsigned _dosretax(unsigned,unsigned);
#pragma aux _dosretax parm [eax][edx] value [eax] modify exact [eax];
int intdos(Registers *,Registers *);
#pragma aux intdos modify exact [eax edx];
int intdos(Registers *in,Registers *out){
 unsigned carry=edx_value(raw_intdos(in,out));
 unsigned result=ebx_value(out->x.eax);
 out->x.cflag=current_eax();
 _dosretax(result,carry);
 return (int)out->x.eax;
}
