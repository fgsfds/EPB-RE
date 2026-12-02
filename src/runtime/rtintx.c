/* Complete pinned int386x CODE; no authored instructions.
 * The retained __int386x helper receives vector/input/output/segments in
 * ESI/EDI/EDX/EBX. It preserves EBP and balances its segment/stack saves;
 * EAX/EBX/ECX/EDX/ESI/EDI are genuine scratch. The compiler naturally saves
 * the output pointer in EBP; no EBP input trick or private getter is used.
 * The native helper writes the output EAX word before returning. Its pinned
 * unsigned-to-signed word interpretation is checked in dosregs.h and the
 * complete dynamic result load matches. No interrupt body is credited here.
 */
#include "dosregs.h"
extern void __int386x(int,Registers *,Registers *,SegmentRegisters *);
#pragma aux __int386x parm [esi][edi][edx][ebx] modify exact [eax ebx ecx edx esi edi];
int int386x(int number,Registers *input,Registers *output,SegmentRegisters *segments){
 __int386x(number,input,output,segments);
 return (int)output->x.eax;
}
