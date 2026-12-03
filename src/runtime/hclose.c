/* Complete pinned DOS handle-close wrapper. A successful close must name
 * a tracked CRT mode slot, as required by the unchanged mode setter.
 * The DOS primitive receives the descriptor in both EAX (initialized seed)
 * and EBX. Its carry result replaces EAX bit31; payload bits are ignored.
 * Six authored interrupt/conversion bytes are audited as assembly.
 */
typedef char SyscallWordWidthCheck[sizeof(int)==4 && sizeof(unsigned)==4 && sizeof(void *)==4?1:-1];
/* All four representation bytes are initialized from the descriptor first.
 * The pinned x86 int has no trap representations; the high byte assignment
 * selects the DOS service in ordinary C before the assembly primitive.
 */
typedef union { int word; struct { unsigned char low,high,b2,b3; } bytes; } DosSeed;
typedef char DosSeedWidthCheck[sizeof(DosSeed)==4?1:-1];
extern int eax_seed(int);
#pragma aux eax_seed = parm [eax] value [eax] modify exact [];
extern int ecx_fd(int);
#pragma aux ecx_fd = parm [ecx] value [ecx] modify exact [];
extern int ebx_fd(int);
#pragma aux ebx_fd = parm [ebx] value [ebx] modify exact [];
extern int close_dos(int,int);
#pragma aux close_dos = "int 21h" "rcl eax,1" "ror eax,1" parm [eax] [ebx] value [eax] modify exact [eax];
extern void __SetIOMode(unsigned,unsigned);
#pragma aux __SetIOMode modify exact [eax edx];
extern void __set_errno(int);
#pragma aux __set_errno modify exact [eax];
int __close(int descriptor){
 DosSeed seed;
 int handle,status;
 descriptor=ecx_fd(descriptor);
 handle=ebx_fd(descriptor);
 seed.word=eax_seed(descriptor);
 seed.bytes.high=0x3e;
 status=close_dos(seed.word,handle);
 if(status>=0){__SetIOMode((unsigned)descriptor,0);return 0;}
 __set_errno(4);return -1;
}
