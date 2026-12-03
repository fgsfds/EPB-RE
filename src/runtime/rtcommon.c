/* Complete native common-init section (system_runtime PART1).
 * Initialize the existing growth-quantum word to32768 before the hosted test.
 * The EAX union starts at full zero; its low byte receives the extender id.
 * Integer comparisons preserve the original signed branches, including the
 * materialized outside-[2,8] boolean. __DPMI_hosted changes EAX only; it may
 * return any int, and exactly1 enables the existing lock sequence.
 *
 * The supplied CODE endpoints are native __GETDS and its end,11 bytes apart.
 * C passes their actual addresses as initialized unsigned words; it neither
 * subtracts unrelated C pointers nor dereferences CODE. The machine boundary
 * preserves native low/high register order (BX/CX base, DI/SI extent), AX0600,
 * INT31 and SBB AX,AX. It retains the immediate subtraction and its third
 * endpoint relocation: C subtraction uses SUB EDX,EAX instead,101 vs105 bytes.
 * The whole33-byte boundary is assembly;72 instruction bytes are compiled C.
 *
 * Only EAX changes at return. Compiler saves/restores EBX/ECX/EDX/ESI/EDI;
 * the primitive has no stack bias, child calls or C memory accesses. Original
 * DPMI success, failure and fault continuations are retained, with no retries.
 */
typedef unsigned U;
typedef unsigned char B;
typedef char Widths[sizeof(U)==4 && sizeof(int)==4 && sizeof(void*)==4 && (B)256==0 ? 1 : -1];
typedef union {U word;B byte[4];} Word;
extern B _Extender;
extern U heap_growth_quantum;
extern char lock_begin[],lock_end[];
extern U eax_word(U),edx_word(U);
#pragma aux eax_word = parm nomemory [eax] value [eax] modify exact nomemory [];
#pragma aux edx_word = parm nomemory [edx] value [edx] modify exact nomemory [];
extern int __DPMI_hosted(void);
#pragma aux __DPMI_hosted modify exact [eax];
extern void lock_region(U,U);
#pragma aux lock_region = "sub edx,offset lock_begin" "mov di,dx" "shr edx,16" "mov si,dx" "mov bx,ax" "shr eax,16" "mov cx,ax" "mov ax,600h" "int 31h" "sbb ax,ax" parm [eax][edx] modify exact [eax ebx ecx edx esi edi];
void __CommonInit(void);
#pragma aux __CommonInit modify exact [eax];
void __CommonInit(void){
 Word ext;U quantum,outside,limit,base;
 ext.word=eax_word(0);quantum=edx_word(0x8000);ext.byte[0]=_Extender;heap_growth_quantum=quantum;
 outside=eax_word((int)ext.word<2 || (int)ext.word>8);
 if(outside && __DPMI_hosted()==1){limit=edx_word((U)lock_end);base=eax_word((U)lock_begin);lock_region(base,limit);}
}
