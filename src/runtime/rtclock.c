/* Complete pinned CRT clock CODE, reconstructed from EPB; no authored code.
 * The native intdos interface accepts the exact 28-byte register block in place.
 * AH=2Ch is its only required input for DOS get-time; other input register bits
 * are ignored by that service. The original native wrapper writes all seven
 * output words before the C accesses CH/CL/DH/DL inside the same union storage.
 * No C expression reads unspecified input bytes. The union represents the
 * pinned little-endian ABI; seven four-byte words and sixteen bytes have the
 * checked 28-byte extent, with ECX at 8 and EDX at 12.
 *
 * Even arbitrary returned bytes <=255 bound the minute/second intermediate
 * by 15555/933555 and the final centiseconds by 93355755. Every shift/add is
 * unsigned and defined; normal DOS time gives 0..8639999. Elapsed time retains
 * the original single-midnight adjustment and modulo-2^32 subtraction.
 *
 * Register-only identities/private outputs refer to genuine initialized states.
 * Each full EAX/EDX read follows a full assignment, or a full zero plus AL/DL
 * update. The elapsed helper reads EAX from clock_value, copies it to EDX and
 * updates EDX on the wrap path; both paths initialize the consumed EDX result.
 * The EBX/ECX start loads do not change those outputs. Getters must stay scoped
 * to this checked emitted context and must not be reused for arbitrary state.
 * Two volatile start reads retain both native memory observations. The original
 * four-byte clock_start remains external original BSS; no storage is created.
 */
typedef union Regs {
 struct { unsigned eax,ebx,ecx,edx,esi,edi,cflag; } x;
 struct { unsigned char al,ah,a2,a3,bl,bh,b2,b3,cl,ch,c2,c3,dl,dh,d2,d3; } h;
} Regs;
typedef char ClockWidthCheck[sizeof(unsigned)==4&&sizeof(void *)==4&&sizeof(Regs)==28?1:-1];
extern int intdos(Regs *,Regs *);
#pragma aux intdos modify exact [eax edx];
extern unsigned char ah_service(unsigned char);
#pragma aux ah_service = parm [ah] value [ah] modify exact [];
extern unsigned eax_word(unsigned),edx_word(unsigned),ebx_word(unsigned);
#pragma aux eax_word = parm [eax] value [eax] modify exact [];
#pragma aux edx_word = parm [edx] value [edx] modify exact [];
#pragma aux ebx_word = parm [ebx] value [ebx] modify exact [];
extern unsigned ecx_word(unsigned),current_eax(void),current_edx(void);
#pragma aux ecx_word = parm [ecx] value [ecx] modify exact [];
#pragma aux current_eax = value [eax] modify exact [];
#pragma aux current_edx = value [edx] modify exact [];
extern unsigned char dl_time(unsigned char),al_time(unsigned char);
#pragma aux dl_time = parm [dl] value [dl] modify exact [];
#pragma aux al_time = parm [al] value [al] modify exact [];
extern volatile unsigned clock_start;
unsigned clock_value(void);
#pragma aux clock_value modify exact [eax];
unsigned clock_value(void){
 Regs r;
 r.h.ah=ah_service(0x2c);
 intdos(&r,&r);
 {
  unsigned hour=edx_word(r.h.ch);
  unsigned minutes,seconds,part;
  eax_word((hour<<4)-hour);
  edx_word(0);
  eax_word(current_eax()<<2);
  dl_time(r.h.cl);
  minutes=edx_word(current_edx()+current_eax());
  eax_word((minutes<<4)-minutes);
  edx_word(current_eax());
  eax_word(0);
  edx_word(current_edx()<<2);
  al_time(r.h.dh);
  seconds=edx_word(current_edx()+current_eax());
  part=eax_word((seconds<<2)-seconds);
  part<<=3;
  seconds=edx_word(seconds+part);
  return (seconds<<2)+r.h.dl;
 }
}
void clock_init(void){clock_start=clock_value();}
unsigned read_clock(void){
 unsigned start,base;
 clock_value();
 start=ebx_word(clock_start);
 edx_word(current_eax());
 if(current_eax()<start)edx_word(current_eax()+8640000U);
 base=ecx_word(clock_start);
 return current_edx()-base;
}
