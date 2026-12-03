/* Complete native debugger entry CODE, reconstructed from pinned EPB OMF.
 * The flag's one-byte DATA is pinned against its native owner and retained
 * in place. A zero flag returns zero without touching the message.
 * The actual far-pointer ABI supplies offset EAX and selector DX; the pinned
 * casts extract the offset and zero-extend the selector, matching AND EDX.
 * Neither C nor the primitive dereferences the message, including NULL.
 *
 * The breakpoint protocol pushes the selector then offset, executes INT3,
 * and jumps over the six-byte WVIDEO marker. A returning debugger resumes at
 * MOV EAX,1, then ADD ESP,8 restores the entry stack. Those two instructions
 * remain inside the same opaque primitive: splitting the biased stack across
 * C causes an additional EBP frame. All other GP registers remain native.
 * No C access or child call occurs while ESP is biased. Normal return and
 * fault/trap behavior are retained; no debugger-presence assumption is added.
 * Thirteen authored instruction bytes and six marker-data bytes are separate
 * from nineteen compiler-generated C bytes. No filler or output patching.
 */
typedef unsigned U;
typedef char Widths[sizeof(U)==4 && sizeof(void*)==4 && sizeof(void __far *)==6 ? 1 : -1];
unsigned char __WD_Present=0;
extern int debugger_trap(const char *,U);
#pragma aux debugger_trap = "push edx" "push eax" "int 3" "jmp debugger_message" "db 'WVIDEO'" "debugger_message: mov eax,1" "add esp,8" parm [eax][edx] value [eax] modify exact [eax];
int __EnterWVIDEO(const char __far *message){
 if(__WD_Present) return debugger_trap((const char *)message,(U)(__segment)message);
 return 0;
}
