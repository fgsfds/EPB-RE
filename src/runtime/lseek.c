/* Complete native DOS seek wrapper. The original near stack output is four
 * writable bytes; protected DS/SS share the pinned flat address space.
 * The full descriptor seeds EAX before the origin replaces its low byte.
 * The DOS primitive writes both output words before C reads the position.
 * Its 22 authored setup/interrupt/store/carry bytes remain counted assembly.
 */
typedef char SeekWidthCheck[sizeof(int)==4 && sizeof(long)==4 && sizeof(unsigned)==4 && sizeof(void *)==4?1:-1];
typedef union { int word; struct { unsigned char low,b1,b2,b3; } bytes; } SeekSeed;
extern int eax_seed(int);
#pragma aux eax_seed = parm [eax] value [eax] modify exact [];
extern int seek_dos(int,int,long,unsigned *);
#pragma aux seek_dos = "mov ah,42h" "mov ecx,edx" "shr ecx,16" "int 21h" "mov word ptr ss:[edi],ax" "mov word ptr ss:[edi+2],dx" "rcl eax,1" "ror eax,1" parm [eax] [ebx] [edx] [edi] value [eax] modify exact [eax ecx edx];
extern unsigned edx_word(unsigned);
#pragma aux edx_word = parm [edx] value [edx] modify exact [];
extern int __set_errno_dos(unsigned);
#pragma aux __set_errno_dos modify exact [eax];
long lseek(int descriptor,long offset,int origin){
 unsigned position;
 SeekSeed seed;
 int result;
 unsigned error;
 seed.word=eax_seed(descriptor);
 seed.bytes.low=(unsigned char)origin;
 result=seek_dos(seed.word,descriptor,offset,&position);
 error=edx_word((unsigned)result);
 if(result<0){__set_errno_dos((unsigned short)error);return -1L;}
 return (long)position;
}
