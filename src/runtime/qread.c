/* Complete pinned low-level DOS read wrapper. The buffer has the native
 * writable range for the requested count. EAX starts with the real descriptor;
 * DOS updates its result and carry, then the converter sets bit31 from carry.
 * The returned packed word is fully initialized, including retained seed bits.
 * Eight authored syscall/conversion bytes are audited as assembly.
 */
typedef char SyscallWordWidthCheck[sizeof(int)==4 && sizeof(unsigned)==4 && sizeof(void *)==4?1:-1];
extern int read_dos(int,int,void *,unsigned);
#pragma aux read_dos = "mov ah,3fh" "int 21h" "rcl eax,1" "ror eax,1" parm [eax] [ebx] [edx] [ecx] value [eax] modify exact [eax];
extern unsigned edx_word(unsigned);
#pragma aux edx_word = parm [edx] value [edx] modify exact [];
extern int __set_errno_dos(unsigned);
#pragma aux __set_errno_dos modify exact [eax];
int __qread(int descriptor,void *buffer,unsigned length){
 int result=read_dos(descriptor,descriptor,buffer,length);
 unsigned saved=edx_word((unsigned)result);
 if(result<0)return __set_errno_dos((unsigned short)saved);
 return result;
}
