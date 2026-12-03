/* Complete power error adapter; all error-byte values are handled.
 * EAX is fully initialized from that byte before the two code getters.
 * No code getter follows a floating comparison, which changes AX status.
 * Negated comparisons preserve the original unordered/NaN branch behavior.
 */
#include "mathctx.h"
extern double __math2err(unsigned,const double *,const double *);
#pragma aux __math2err value [8087] modify exact [eax ebx edx];
extern unsigned current_word(void);
#pragma aux current_word = value [eax] modify exact [];
extern unsigned eax_word(unsigned);
#pragma aux eax_word = parm [eax] value [eax] modify exact [];
double __pow87_err(double,double,unsigned char);
#pragma aux __pow87_err parm [] value [8087] modify exact [];
double __pow87_err(double first,double second,unsigned char error) {
 unsigned flags;

 double result;
 eax_word(error);
 if((int)current_word()<=1){
  if((unsigned char)current_word()==0){
   if(!(second<=0.0)){result=0.0;goto done;}
   if(second<0.0)flags=0x8047;else flags=0x4047;
  }else flags=0x2047;
 }else {
  if(second<=0.0){result=0.0;goto done;}
  if(!(first<=0.0))flags=0x8107;else flags=0x1107;
 }
 result=__math2err(flags,&first,&second);
done:
 return result;
}
