/* Complete pinned low-level DOS read wrapper. The buffer has the native
 * writable range for the requested count. EAX starts with the real descriptor;
 * DOS updates its result and carry, then the converter sets bit31 from carry.
 * The returned packed word is fully initialized, including retained seed bits.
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
extern unsigned ecx_count(unsigned);
#pragma aux ecx_count = parm [ecx] value [ecx] modify exact [];
extern int ebx_fd(int);
#pragma aux ebx_fd = parm [ebx] value [ebx] modify exact [];
extern int read_dos(int,int,void *,unsigned);
#pragma aux read_dos = "int 21h" "rcl eax,1" "ror eax,1" parm [eax] [ebx] [edx] [ecx] value [eax] modify exact [eax];
extern unsigned edx_word(unsigned);
#pragma aux edx_word = parm [edx] value [edx] modify exact [];
extern int __set_errno_dos(unsigned);
#pragma aux __set_errno_dos modify exact [eax];
int __qread(int descriptor,void *buffer,unsigned length){
 DosSeed seed;
 int result;
 unsigned saved;
 length=ecx_count(length);
 descriptor=ebx_fd(descriptor);
 seed.word=eax_seed(descriptor);
 seed.bytes.high=0x3f;
 result=read_dos(seed.word,descriptor,buffer,length);
 saved=edx_word((unsigned)result);
 if(result<0)return __set_errno_dos((unsigned short)saved);
 return result;
}
