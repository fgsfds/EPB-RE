/* Complete one-/two-argument exception constructor.
 * Internal tags have function ID (flags & 31) in1..23 and at least one
 * class bit in0x0fc0; inputs address readable doubles. These are the original
 * helper preconditions. Each result and record field is initialized before
 * the handler call; class and result priority match the native section.
 */
#include "mathctx.h"
extern const char * const MathFuncNames[23];
extern double _HugeValue;
extern double _matherr(MathError *);
#pragma aux _matherr value [8087] modify exact [eax];
double __math2err(unsigned,const double *,const double *);
#pragma aux __math2err value [8087] modify exact [eax ebx edx];
double __math1err(unsigned flags,const double *argument);
#pragma aux __math1err value [8087] modify exact [eax edx];
double __math1err(unsigned flags,const double *argument) {
 return __math2err(flags,argument,argument);
}
double __math2err(unsigned flags,const double *first,const double *second) {
 MathError error;
 int kind;
 error.argument1=*first;
 error.argument2=*second;
 if(flags&0x40)kind=1;
 else if(flags&0x80)kind=2;
 else if(flags&0x100)kind=3;
 else if(flags&0x800)kind=4;
 else if(flags&0x200)kind=6;
 else if(flags&0x400)kind=5;
 error.name=MathFuncNames[(flags&31U)-1U];
 error.type=kind;
 if(flags&0x1000)error.result=-_HugeValue;
 else if(flags&0x2000)error.result=0.0;
 else if(flags&0x4000)error.result=1.0;
 else if(flags&0x8000)error.result=_HugeValue;
 else error.result=*second;
 return _matherr(&error);
}
