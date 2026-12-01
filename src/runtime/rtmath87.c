/* Complete general x87 error adapter. Function IDs are1..23.
 * EDX first holds a zero-extended function code, then an argument pointer.
 * EBX is initialized before BH flag updates. The domain union initializes
 * all of EAX before its AH update; both paths prepare EAX/EDX before call.
 * No getter reads a register after its phase has ended.
 */
#include "mathctx.h"
extern double __math1err(unsigned,const double *);
#pragma aux __math1err value [8087] modify exact [eax edx];
extern unsigned char al_byte(unsigned char);
#pragma aux al_byte = parm [al] value [al] modify exact [];
extern unsigned char bh_byte(unsigned char);
#pragma aux bh_byte = parm [bh] value [bh] modify exact [];
extern unsigned char dh_byte(unsigned char);
#pragma aux dh_byte = parm [dh] value [dh] modify exact [];
extern unsigned eax_word(unsigned);
#pragma aux eax_word = parm [eax] value [eax] modify exact [];
extern unsigned edx_word(unsigned);
#pragma aux edx_word = parm [edx] value [edx] modify exact [];
extern unsigned ebx_word(unsigned);
#pragma aux ebx_word = parm [ebx] value [ebx] modify exact [];
extern unsigned current_word(void);
#pragma aux current_word = value [eax] modify exact [];
extern unsigned current_code(void);
#pragma aux current_code = value [edx] modify exact [];
extern unsigned current_flags(void);
#pragma aux current_flags = value [ebx] modify exact [];
extern unsigned char current_bh(void);
#pragma aux current_bh = value [bh] modify exact [];
extern unsigned char current_dh(void);
#pragma aux current_dh = value [dh] modify exact [];
extern const double *edx_argument(const double *);
#pragma aux edx_argument = parm [edx] value [edx] modify exact [];
extern const double *current_argument(void);
#pragma aux current_argument = value [edx] modify exact [];
typedef union Flags {unsigned word;unsigned char bytes[4];} Flags;
double __math87_err(double,unsigned char);
#pragma aux __math87_err parm [] value [8087] modify exact [];
double __math87_err(double input,unsigned char function) {
 double result;
 switch(function){
 case 1:case 2:case 3:{
  Flags domain;domain.word=(unsigned)al_byte(function|0x40);
  edx_argument(&input);
  domain.bytes[1]|=0x20;eax_word(domain.word);goto call;}
 case 4:if(input<0.0){result=0.0;goto done;}break;
 }
 edx_word(function);ebx_word(current_code());bh_byte(current_bh()|0x81);
 if(current_code()==6 && input<0.0){dh_byte(current_dh()|0x11);ebx_word(current_code());}
 edx_argument(&input);eax_word(current_flags());
call:
 result=__math1err(current_word(),current_argument());
done:
 return result;
}
