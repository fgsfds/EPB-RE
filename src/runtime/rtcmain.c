/* Complete historical __CMain CODE, reconstructed from pinned EPB OMF.
 * The caller-visible spelling has no usual trailing underscore. Main's
 * ordinary caller-saved EAX/EBX/ECX may change; native EDX and EBP restore.
 * stackavail uses EAX only. Actual common initialization saves EBX/ECX/EDX/
 * ESI/EDI and returns EAX; its contract below follows that implementation.
 *
 * The stack primitive is the pinned Watcom MALLOC.H __doalloca operation.
 * Its sole SUB ESP,EAX instruction is authored (two bytes), not C credit.
 * It changes ESP explicitly, returns the real resulting ESP and touches no
 * memory itself. Compiler frame generation saves EBP, holds the old ESP in
 * EBP and restores ESP before return, on both allocation and failure paths.
 * No C stack local is accessed through a stale ESP while allocation is live.
 * All child calls balance their stack and preserve the EBP frame.
 *
 * Rounded requested size is unsigned modulo 2^32. The original strict
 * size<stackavail test, including size zero and wrapped values, is retained.
 * Both actual request-word reads remain distinct. The global end marker uses
 * native modulo-32 address arithmetic even on the null-allocation path; C
 * must not use null-pointer arithmetic to form it. Integer/pointer conversion
 * is the pinned flat 32-bit implementation; no marker dereference occurs here.
 * Common initialization, main(argc,argv), exit(status), and a returning-exit
 * epilogue remain ordered. No false noreturn or synthetic failure is added.
 */
typedef char Widths[sizeof(unsigned)==4&&sizeof(void*)==4?1:-1];
extern volatile unsigned _ASTACKSIZ;
extern void *_ASTACKPTR;
extern char **___Argv;
extern int ___Argc;
extern unsigned stackavail(void);
#pragma aux stackavail modify exact [eax];
extern void *__doalloca(unsigned);
#pragma aux __doalloca = "sub esp,eax" parm nomemory [eax] value [esp] modify exact nomemory [esp];
extern void __CommonInit(void);
#pragma aux __CommonInit modify exact [eax];
extern int main(int,char **);
extern void exit(int);
void _CMain(void);
#pragma aux _CMain "__CMain" modify exact [eax ebx ecx];
void _CMain(void){
 unsigned size=(_ASTACKSIZ+3U)&~3U;
 void *space=size<stackavail()?__doalloca(size):0;
 _ASTACKPTR=(void*)((unsigned)space+_ASTACKSIZ);
 __CommonInit();
 exit(main(___Argc,___Argv));
}
