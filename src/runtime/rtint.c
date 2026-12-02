/* Complete pinned int386 CODE; no authored instructions or new storage.
 * The twelve-byte segment block is fully written by the original segread.
 * That helper changes only EAX and preserves the EDX input, EBX output and
 * ECX segment pointer; the original vector is saved across it. The complete
 * segment block stays live until int386x returns. Input/output blocks may
 * alias; no restrict qualifier, new validation or interrupt mask is added.
 * Register declarations are compatible with the production DPMI caller.
 */
#include "dosregs.h"
extern void segread(SegmentRegisters *);
#pragma aux segread modify exact [eax];
extern int int386x(int,Registers *,Registers *,SegmentRegisters *);
#pragma aux int386x modify exact [eax ebx ecx edx];
int int386(int,Registers *,Registers *);
#pragma aux int386 modify exact [eax ebx edx];
int int386(int number,Registers *input,Registers *output){
 SegmentRegisters segments;
 segread(&segments);
 return int386x(number,input,output,&segments);
}
