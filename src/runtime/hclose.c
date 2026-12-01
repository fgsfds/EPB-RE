/* Complete pinned DOS handle-close wrapper. A successful close must name
 * a tracked CRT mode slot, as required by the unchanged mode setter.
 * The DOS primitive receives the descriptor in both EAX (initialized seed)
 * and EBX. Its carry result replaces EAX bit31; payload bits are ignored.
 * Eight authored syscall/conversion bytes are audited as assembly.
 */
typedef char SyscallWordWidthCheck[sizeof(int)==4 && sizeof(unsigned)==4 && sizeof(void *)==4?1:-1];
extern int close_dos(int,int);
#pragma aux close_dos = "mov ah,3eh" "int 21h" "rcl eax,1" "ror eax,1" parm [eax] [ebx] value [eax] modify exact [eax];
extern void __SetIOMode(unsigned,unsigned);
#pragma aux __SetIOMode modify exact [eax edx];
extern void __set_errno(int);
#pragma aux __set_errno modify exact [eax];
int __close(int descriptor){
 int status=close_dos(descriptor,descriptor);
 if(status>=0){__SetIOMode((unsigned)descriptor,0);return 0;}
 __set_errno(4);return -1;
}
