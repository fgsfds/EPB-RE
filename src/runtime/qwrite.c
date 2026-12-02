/* Complete native low-level write wrapper, with append-mode seek.
 * DOS primitives account for 29 authored bytes; all other instructions are C.
 * The buffer has the native readable extent for the requested count. DOS
 * length/zero-length behavior and the CRT's existing handle context remain.
 *
 * write_seed reads a private, fully initialized EAX output, only at the merge
 * of two proven producers: __IOMode or append_dos. The complete audited code
 * between producer and read changes no EAX bit. It is not an entry getter.
 * current_edx is read only after edx_result assigns the full write result;
 * the optional errno setter preserves that register. Error returns bypass it.
 */
typedef char WriteWordCheck[sizeof(int)==4 && sizeof(unsigned)==4 && sizeof(unsigned short)==2 && sizeof(void *)==4?1:-1];
typedef union {unsigned word;struct {unsigned char low,high,b2,b3;} bytes;} DosSeed;
typedef union {volatile int word;unsigned short error;} Status;
typedef char WriteStorageCheck[sizeof(DosSeed)==4 && sizeof(Status)==4?1:-1];
extern unsigned eax_seed(unsigned);
#pragma aux eax_seed = parm [eax] value [eax] modify exact [];
/* Full EDX was assigned by edx_result on every reaching path. */
extern int current_edx(void);
#pragma aux current_edx = value [edx] modify exact [];
extern unsigned __IOMode(int);
#pragma aux __IOMode modify exact [eax];
extern int append_dos(unsigned,int,unsigned);
#pragma aux append_dos = "mov ah,42h" "mov ecx,edx" "shr ecx,16" "int 21h" "rcl dx,1" "ror dx,1" "shl edx,16" "mov dx,ax" parm [eax] [ebx] [edx] value [edx] modify exact [eax ecx edx];
/* Secondary EAX output of the immediately preceding native producer. */
extern unsigned write_seed(void);
#pragma aux write_seed = value [eax] modify exact [];
extern int write_dos(unsigned,int,const void *,unsigned);
#pragma aux write_dos = "mov ah,40h" "int 21h" "rcl eax,1" "ror eax,1" parm [eax] [ebx] [edx] [ecx] value [eax] modify exact [eax];
extern int edx_result(int);
#pragma aux edx_result = parm [edx] value [edx] modify exact [];
extern int __set_errno_dos(unsigned);
#pragma aux __set_errno_dos modify exact [eax];
extern void __set_errno(int);
#pragma aux __set_errno modify exact [eax];
int __qwrite(int descriptor,const void *buffer,unsigned length){
 Status status;int result;unsigned mode=__IOMode(descriptor);
 if(mode&128){
  DosSeed append;
  append.word=eax_seed(mode);
  append.bytes.low=2;
  result=append_dos(append.word,descriptor,0);
  status.word=result;
  if(result<0){
error:
   return __set_errno_dos(status.error);
  }
 }
 result=write_dos(write_seed(),descriptor,buffer,length);
 status.word=result;
 edx_result(result);
 if(result<0)goto error;
 if((unsigned)result!=length)__set_errno(12);
 return current_edx();
}
