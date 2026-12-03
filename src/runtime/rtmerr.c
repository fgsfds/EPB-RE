/* Complete callback setter, diagnostic reporter and math-error handler.
 * The callback is callable when invoked; an unhandled record has kind1..6
 * and a valid name. The full literal block matches retained CONST, including
 * the messages addressed by the unchanged external Msgs pointer table.
 */
#include "mathctx.h"
#include "crtstrm.h"
extern MathHandler _RWD_matherr;
extern const char * const Msgs[7];
extern Stream *__get_std_stream(unsigned);
#pragma aux __get_std_stream modify exact [eax];
extern int fputs(const char *,Stream *);
#pragma aux fputs modify exact [eax edx];
extern int fputc(int,Stream *);
#pragma aux fputc modify exact [eax edx];
extern void __set_EDOM(void),__set_ERANGE(void);
#pragma aux __set_EDOM modify exact [eax];
#pragma aux __set_ERANGE modify exact [eax];
void _set_matherr(MathHandler handler) {_RWD_matherr=handler;}
void __rterrmsg(int type,const char *name) {
 Stream *stream=__get_std_stream(2);
 fputs(Msgs[type],stream);
 fputs("Domain error\0Argument singularity\0Overflow range error\0Underflow range error\0Total loss of significance\0Partial loss of significance\0 in "+133,stream);
 fputs(name,stream);
 fputc(10,stream);
}
double _matherr(MathError *error);
#pragma aux _matherr value [8087] modify exact [eax];
double _matherr(MathError *error) {
 if(!_RWD_matherr(error)){
  __rterrmsg(error->type,error->name);
  if(error->type==1)__set_EDOM();else __set_ERANGE();
 }
 return error->result;
}
