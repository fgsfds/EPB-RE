/*
Copyright (C) 1994-1995 Apogee Software, Ltd.

This program is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

*/

/* MACT utilities reconstruction, not historical source identity.
 * Numeric/endian/heapsort bodies derive from this preserved ROTT source.
 * Extra NULs after four messages express eight measured CONST alignment
 * bytes; original source spelling/intent is not established.
 * Other functions reconstructed from original native roles, 2026-11-15.
 * JFMACT creative interpolation is role reference only, not source identity. */
/* EPB adaptation of abedegno/duke3d-1.3d revision
 * 69037cb710a2017f55da983754fc72e225789cc0, src/mact/util_lib.c.
 * This is a modern reconstruction, not recovered historical UTIL_LIB.C.
 * GPL text: ../audio/COPYING.
 *
 * CheckParm uses the original CRT argv objects. DOS EXEC specifies a128-byte
 * PSP tail including count and CR (MS-DOS Encyclopedia, SectionV, Function4BH:
 * https://www.pcjs.org/documents/books/mspl13/msdos/encyclopedia/section5/).
 * Pinned _cstart_ sets EDI=PSP+81h, copies its counted tail and appends NUL;
 * see startup +AEh/+1C5h..+1E5h and the __LpCmdLine store at+273h.
 * environment_runtime.asm copies that tail, then only removes quoting and
 * separators; it performs no response/environment argument expansion.
 * Thus argv[1..argc-1] strings have at most126 characters, plus NUL; the128-
 * byte copy fits, and at most126 non-program arguments keep c below255.
 * Allocation failure sets argc=0, so no argv access occurs. argv and check
 * strings are valid/stable during the call; only the local copy is tokenized.
 * argv[0] is never copied. No arbitrary long-command-line bound is assumed.
 *
 * Hex accumulation, endian shifts and all heap-offset arithmetic use modulo32
 * unsigned words. Watcom's checked two's-complement conversion supplies signed
 * comparisons. Base is an integer address, so base-width never forms a C
 * pointer before an array. Each callback receives the resulting native flat
 * address; source C does not dereference or invent storage for those addresses.
 *
 * The7-byte divide boundary consumes the real EDX numerator and EBX divisor,
 * copies the low word into EAX, sign-extends EDX, then IDIVs. Zero and INT_MIN/-1
 * retain native faults after publishing n. No padding/dummy operands are used.
 * Four6-byte indirect CALL sites retain callbacks' actual EAX/EDX pointer ABI
 * without C calls through mismatched function types. Compare returns int EAX;
 * switch has no result. Valid native callbacks preserve other GP registers
 * and stack balance, may change memory/reenter, and may fault. Global and
 * static sort state is reloaded in the original order after calls.
 *
 * Error's reentrant guard can return. Keep the actual4-byte-slot variadic
 * cursor and its explicit clear; no exit/allocator failure is assumed noreturn.
 * SafeMalloc/Realloc may leave NULL, and SafeFree(NULL) still calls free after
 * a returning Error. SafeRealloc requires a writable void-pointer slot.
 * The sift helper's unused implicit-int return is never consumed.
 * MotoShort/MotoLong fall through alignment instructions to the public Intel
 * identity RETs; those executed no-ops are instruction bytes, not padding.
 */
typedef char UtilityWidths[sizeof(unsigned)==4 && sizeof(int)==4 && sizeof(long)==4 && sizeof(short)==2 && sizeof(void*)==4 && sizeof(void(*)(void))==4 && (unsigned char)~0U==255 && (char)-1>0 && (long)~0UL==-1L?1:-1];
#define NULL ((void *)0)
typedef char *va_list[1];
#define va_start(ap,last) ((ap)[0]=(char *)(&(last)+1))
#define va_end(ap) ((ap)[0]=(char *)0)
extern int vprintf(const char *,char **),printf(const char *,...);
extern void exit(int);
extern char *strcpy(char *,const char *),*strtok(char *,const char *);
#pragma intrinsic(strcpy)
extern int stricmp(const char *,const char *);
extern long atol(const char *);
extern void *malloc(unsigned long),*realloc(void *,unsigned long);
extern unsigned long _msize(void *);
extern void free(void *);
extern int _argc;
extern char **_argv;
typedef unsigned char byte;
static void (*ShutDown)(void) = NULL;
void RegisterShutdownFunction(void (*sh)(void)) { ShutDown=sh; }
void Error(char *error, ...)
{
    va_list va;
    static int inerror = 0;
    if (inerror) return;
    inerror=1;
    if (ShutDown) ShutDown();
    va_start(va,error);
    vprintf(error,va);
    va_end(va);
    printf("\n\0\0");
    exit(1);
}
char CheckParm(char *check)
{
    char c;
    char buffer[128];
    char delimiters[]="\\-/";
    char *p;
    for(c=1;c<_argc;c++) {
        strcpy(buffer,_argv[c]);
        p=strtok(buffer,delimiters);
        if(p && !stricmp(check,p)) return c;
    }
    return 0;
}
long ParseHex (char *hex)
{
	char	*str;
	unsigned long	num;

	num = 0;
	str = hex;

	while (*str)
	{
		num <<= 4;
		if (*str >= '0' && *str <= '9')
			num += *str-'0';
		else if (*str >= 'a' && *str <= 'f')
			num += 10 + *str-'a';
		else if (*str >= 'A' && *str <= 'F')
			num += 10 + *str-'A';
		else
			Error ("Bad hex number: %s\0",hex);
		str++;
	}

	return num;
}

long ParseNum (char *str)
{
	if (str[0] == '$')
		return ParseHex (str+1);
	if (str[0] == '0' && str[1] == 'x')
		return ParseHex (str+2);
	return atol (str);
}

short	MotoShort (short l)
{
	byte	b1,b2;

	b1 = l&255;
	b2 = (l>>8)&255;

	return (b1<<8) + b2;
}

short	IntelShort (short l)
{
	return l;
}

long	MotoLong (long l)
{
	byte	b1,b2,b3,b4;

	b1 = l&255;
	b2 = (l>>8)&255;
	b3 = (l>>16)&255;
	b4 = (l>>24)&255;

	return ((unsigned long)b1<<24) + ((unsigned long)b2<<16) + ((unsigned long)b3<<8) + b4;
}

long	IntelLong (long l)
{
	return l;
}

typedef int (*PFI)();           /* pointer to a function returning int  */
typedef void (*PFV)();           /* pointer to a function returning int  */
static PFI Comp;                        /* pointer to comparison routine                */
static PFV Switch;                        /* pointer to comparison routine                */
static int Width;                       /* width of an object in bytes                  */
static unsigned Base;                      /* pointer to element [-1] of array             */

#define ADD32(a,b) ((int)((unsigned)(a)+(unsigned)(b)))
#define SUB32(a,b) ((int)((unsigned)(a)-(unsigned)(b)))
#define MUL32(a,b) ((int)((unsigned)(a)*(unsigned)(b)))
#define AT(offset) ((char *)(Base+(unsigned)(offset)))
extern int divide_width(int,int);
#pragma aux divide_width = "mov eax,edx" "sar edx,31" "idiv ebx" parm nomemory [edx] [ebx] value [eax] modify exact nomemory [eax edx];
extern int call_compare(char *,char *);
#pragma aux call_compare = "call dword ptr Comp" parm [eax] [edx] value [eax] modify exact [eax edx];
extern void call_switch(char *,char *);
#pragma aux call_switch = "call dword ptr Switch" parm [eax] [edx] modify exact [eax edx];
static int newsift_down(int,int);
void HeapSort(char * base, int nel, int width, int (*compare)(), void (*switcher)())
{
static int i,n,stop;
   Width=width;
   Comp= compare;
   Switch= switcher;
   n=MUL32(nel,Width);
   Base=(unsigned)base-(unsigned)Width;
   for (i=MUL32(divide_width(n,Width)/2,Width); i>=Width; i=SUB32(i,Width)) newsift_down(i,n);
   stop=ADD32(Width,Width);
   for (i=n; i>=stop; )
      {
      call_switch(base,AT(i));
      newsift_down(Width,i=SUB32(i,Width));
      }

}

/*---------------------------------------------------------------------------*/
static newsift_down(L,U) int L,U;
{  int c;

   while(1)
      {c=ADD32(L,L);
      if(c>U) break;
      if( (ADD32(c,Width) <= U) && (call_compare((char *)(Base+(unsigned)c+(unsigned)Width),AT(c))>0) ) c=ADD32(c,Width);
      {
      unsigned address=Base;
      if (call_compare((char *)(address+(unsigned)L),(char *)(address+(unsigned)c))>=0) break;
      }
      {
      unsigned address=Base;
      call_switch((char *)(address+(unsigned)L),(char *)(address+(unsigned)c));
      }
      L=c;
      }
}

void *SafeMalloc(unsigned long size)
{
    void *p;
    p=malloc(size);
    if (!p) Error("SafeMalloc failure for %lu bytes\0\0\0",size);
    return p;
}
unsigned long SafeMallocSize(void *ptr) { return _msize(ptr); }
void SafeRealloc(void **ptr,long size)
{
    *ptr=realloc(*ptr,size);
    if(!*ptr) Error("SafeRealloc failure for %ld bytes\0\0",size);
}
void SafeFree(void *ptr)
{
    if(!ptr) Error("SafeFree : Tried to free a freed pointer\n");
    free(ptr);
}
