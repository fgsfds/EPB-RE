/* Complete logarithm error adapter. The first stack packet is an
 * eight-byte binary64 union, matching the native double payload; its value
 * member is passed by address to the next helper. Function IDs after masking
 * are1..23. Zero classification reads initialized unsigned representation
 * words and treats both signed zeros as zero without a floating operation.
 */
#include "mathctx.h"
extern unsigned edx_word(unsigned);
#pragma aux edx_word = parm [edx] value [edx] modify exact [];
extern unsigned ebx_word(unsigned);
#pragma aux ebx_word = parm [ebx] value [ebx] modify exact [];
extern double __math1err(unsigned,const double *);
#pragma aux __math1err value [8087] modify exact [eax edx];
double __log87_err(Binary64,unsigned);
#pragma aux __log87_err parm [] value [8087] modify exact [];
double __log87_err(Binary64 input,unsigned function) {
 function&=31U;
 if(function!=8){
  unsigned high=edx_word(input.words[1]);
  unsigned low=ebx_word(input.words[0]);
  if(!(high&0x7fffffffU) && !low){function|=0x1080;goto call;}
 }
 function|=0x1040;
call:
 return __math1err(function,&input.value);
}
