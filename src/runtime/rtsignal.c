/* Complete signal CODE, including its compiler-generated dispatch table.
 * raise uses the original table-before-switch order; its input domain is
 * 0..12 (the twelve signals, plus the bounded invalid-zero case). Invoked
 * table entries are callable handlers or one of the three sentinels.
 * incoming_code reads the initialized EAX parameter only after EDX-only
 * filtering; EAX is unchanged up to that transfer. The EDX FPE channel is
 * additional callback context alongside its single C formal argument.
 */
#include "sigctx.h"
extern SignalHandler SignalTable[13];
extern AbortHandler __abort;
extern void __set_errno(int);
#pragma aux __set_errno modify exact [eax];
extern void __restore_int23(void),__grab_int23(void);
extern void __restore_int_ctrl_break(void),__grab_int_ctrl_break(void),__grab_fpe(void);
#pragma aux __restore_int23 modify exact [eax];
#pragma aux __grab_int23 modify exact [eax];
#pragma aux __restore_int_ctrl_break modify exact [eax];
#pragma aux __grab_int_ctrl_break modify exact [eax];
#pragma aux __grab_fpe modify exact [eax];
extern void __terminate(void);
#pragma aux __terminate modify exact [eax];
extern SignalHandler edx_handler(SignalHandler);
#pragma aux edx_handler = parm [edx] value [edx] modify exact [];
extern int incoming_code(void);
#pragma aux incoming_code = value [eax] modify exact [];
extern int esi_int(int);
#pragma aux esi_int = parm [esi] value [esi] modify exact [];
extern int edx_int(int);
#pragma aux edx_int = parm [edx] value [edx] modify exact [];
int raise(int);
void __sigabort(void) {raise(1);}
void __sigfpe_handler(int code);
#pragma aux __sigfpe_handler parm [eax] modify exact [eax];
void __sigfpe_handler(int code) {
 SignalHandler action=edx_handler(SignalTable[2]);
 if(action!=SIG_IGN && action!=SIG_DFL && action!=SIG_ERR){
  int number=esi_int(2);
  edx_int(incoming_code()); /* EAX input is preserved until this ABI transfer. */
  SignalTable[2]=(SignalHandler)(unsigned)number;
  action(number);
 }
}
SignalHandler signal(int number,SignalHandler action) {
 SignalHandler old;
 if(number<1||number>12){__set_errno(9);return SIG_ERR;}
 __abort=__sigabort;
 if(number==4){
  if(action==SIG_DFL)__restore_int23();
  else if(action!=SIG_ERR)__grab_int23();
 }else if(number==7){
  if(action==SIG_DFL)__restore_int_ctrl_break();
  else if(action!=SIG_ERR)__grab_int_ctrl_break();
 }else if(number==2 && action!=SIG_DFL && action!=SIG_ERR)__grab_fpe();
 old=SignalTable[number];SignalTable[number]=action;return old;
}
int raise(int number) {
 SignalHandler action=SignalTable[number];
 switch(number){
 case 2:__sigfpe_handler(0x8c);break;
 case 1:if(action==SIG_DFL)__terminate();
 /* Preserve the native abort-to-INT23 fallthrough if termination returns. */
 case 4:
  if(action!=SIG_IGN && action!=SIG_DFL && action!=SIG_ERR){
   SignalTable[number]=SIG_DFL;__restore_int23();action(number);
  }
  break;
 case 7:
  if(action!=SIG_IGN && action!=SIG_DFL && action!=SIG_ERR){
   SignalTable[number]=SIG_DFL;__restore_int_ctrl_break();action(number);
  }
  break;
 case 3:case 5:case 6:case 8:case 9:case 10:case 11:case 12:
  if(action!=SIG_IGN && action!=SIG_DFL && action!=SIG_ERR){
   SignalTable[number]=SIG_DFL;action(number);
  }
  break;
 default:return -1;
 }
 return 0;
}
