/* Complete native GUS timer CODE, reconstructed from pinned EPB OMF.
 * The four-byte adlib_timer_mask BSS is retained at its original address.
 * Its byte stores use unsigned-char aliasing of the actual low byte; full
 * word reads preserve all native bits. AdLib control is a byte, while
 * gf1_timer_control is a separate halfword port object, as the fixups prove.
 *
 * Each entry primitive preserves the native PUSHF16/CLI/semaphore/handler
 * setup order. Handler registration accepts NULL and returns a full EAX
 * status, preserving ECX and the other GP registers. The primitives assign
 * EDX explicitly; no fictitious clobber is added to the semaphore helper.
 * PUSHF16 biases ESP by-2. Fixed EBP frames remain valid, all child calls
 * balance their own stack, no C access uses ESP-relative storage while
 * biased, and every returning error/success path restores FLAGS once.
 *
 * current_port reads EAX after a full zero and initialized AX port load,
 * except the first enable write: its high bits come from registration's
 * full zero success result. current_data follows a full EDX assignment or
 * an explicit zero plus initialized DL. Error returns read the saved full
 * registration result; gf1_leave and POPF do not change EDX. The complete
 * frozen code has no intervening writes to these consumed register bits.
 * Count transfers preserve every input word; there are no added limits.
 * Ninety-two authored instruction bytes, six alignment bytes and544 C
 * instruction bytes are accounted separately in each complete placement.
 */
typedef unsigned U;typedef unsigned short H;typedef unsigned char B;
typedef void (*Handler)(void);
typedef char Widths[sizeof(int)==4&&sizeof(U)==4&&sizeof(H)==2&&sizeof(B)==1&&sizeof(Handler)==4&&(B)256==0?1:-1];
extern B gf1_timer_init_data,gf1_adlib_control;
U adlib_timer_mask;
extern H gf1_register_select,gf1_data_high,gf1_timer_control,gf1_timer_data;
extern void gf1_enter1(void),gf1_leave(void);
#pragma aux gf1_enter1 modify exact [];
#pragma aux gf1_leave modify exact [eax];
extern int gf1_add_timer_handler(int,Handler);
#pragma aux gf1_add_timer_handler modify exact [eax];
extern int outp(U,int);
#pragma aux outp modify exact [eax edx];
extern void flags_end(void);
#pragma aux flags_end = "popf" modify exact [esp];
extern U eax_word(U),edx_word(U),ecx_word(U);
#pragma aux eax_word = parm [eax] value [eax] modify exact [];
#pragma aux edx_word = parm [edx] value [edx] modify exact [];
#pragma aux ecx_word = parm [ecx] value [ecx] modify exact [];
extern B ah_byte(B),dl_byte(B);
#pragma aux ah_byte = parm [ah] value [ah] modify exact [];
#pragma aux dl_byte = parm [dl] value [dl] modify exact [];
int gf1_timer_init(void){
 B init=ah_byte(1);U zero=edx_word(0);gf1_timer_init_data=init;adlib_timer_mask=zero;
 init=dl_byte(0);zero=eax_word(0);gf1_adlib_control=init;return (int)zero;
}
extern Handler ebx_handler(Handler);
#pragma aux ebx_handler = parm [ebx] value [ebx] modify exact [];
extern H ax_port(H);
#pragma aux ax_port = parm [ax] value [ax] modify exact [];
extern U current_port(void),current_data(void);
#pragma aux current_port = value [eax] modify exact [];
#pragma aux current_data = value [edx] modify exact [];
extern int enable2_begin(Handler),enable1_begin(Handler);
#pragma aux enable2_begin = "pushf" "cli" "call gf1_enter1" "mov eax,2" "mov edx,ebx" "call gf1_add_timer_handler" parm [ebx] value [eax] modify exact [eax edx esp];
#pragma aux enable1_begin = "pushf" "cli" "call gf1_enter1" "mov eax,1" "mov edx,ebx" "call gf1_add_timer_handler" parm [ebx] value [eax] modify exact [eax edx esp];
extern void disable1_begin(void),disable2_begin(void);
#pragma aux disable1_begin = "pushf" "cli" "call gf1_enter1" "mov eax,1" "xor edx,edx" "call gf1_add_timer_handler" modify exact [eax edx esp];
#pragma aux disable2_begin = "pushf" "cli" "call gf1_enter1" "mov eax,2" "xor edx,edx" "call gf1_add_timer_handler" modify exact [eax edx esp];
int gf1_enable_timer2(Handler handler,U count){
 int result;B mask;
 handler=ebx_handler(handler);count=ecx_word(count);
 result=enable2_begin(handler);edx_word((U)result);
 if(result){gf1_leave();flags_end();return (int)current_data();}
 edx_word(0x47);ax_port(gf1_register_select);outp(current_port(),(int)current_data());
 eax_word(0);edx_word(count);ax_port(gf1_data_high);outp(current_port(),(int)current_data());
 gf1_adlib_control|=8;
 eax_word(0);edx_word(0x45);ax_port(gf1_register_select);outp(current_port(),(int)current_data());
 edx_word(0);eax_word(0);dl_byte(gf1_adlib_control);ax_port(gf1_data_high);outp(current_port(),(int)current_data());
 mask=dl_byte((B)adlib_timer_mask);eax_word(0);mask=dl_byte(mask|2);ax_port(gf1_timer_control);*(B*)&adlib_timer_mask=mask;
 edx_word(4);outp(current_port(),(int)current_data());
 eax_word(0);edx_word(adlib_timer_mask);ax_port(gf1_timer_data);outp(current_port(),(int)current_data());
 gf1_leave();flags_end();return 0;
}
int gf1_enable_timer1(Handler handler,U count){
 int result;B mask;
 handler=ebx_handler(handler);count=ecx_word(count);
 result=enable1_begin(handler);edx_word((U)result);
 if(result){gf1_leave();flags_end();return (int)current_data();}
 edx_word(0x46);ax_port(gf1_register_select);outp(current_port(),(int)current_data());
 eax_word(0);edx_word(count);ax_port(gf1_data_high);outp(current_port(),(int)current_data());
 gf1_adlib_control|=4;
 eax_word(0);edx_word(0x45);ax_port(gf1_register_select);outp(current_port(),(int)current_data());
 edx_word(0);eax_word(0);dl_byte(gf1_adlib_control);ax_port(gf1_data_high);outp(current_port(),(int)current_data());
 mask=dl_byte((B)adlib_timer_mask);eax_word(0);mask=dl_byte(mask|1);ax_port(gf1_timer_control);*(B*)&adlib_timer_mask=mask;
 edx_word(4);outp(current_port(),(int)current_data());
 eax_word(0);edx_word(adlib_timer_mask);ax_port(gf1_timer_data);outp(current_port(),(int)current_data());
 gf1_leave();flags_end();return 0;
}
void gf1_disable_timer1(void){
 B control,mask;
 disable1_begin();
 control=ah_byte(gf1_adlib_control);mask=dl_byte((B)adlib_timer_mask);control=ah_byte(control&0xfb);mask=dl_byte(mask&0xfe);
 gf1_adlib_control=control;*(B*)&adlib_timer_mask=mask;
 eax_word(0);edx_word(0x45);ax_port(gf1_register_select);outp(current_port(),(int)current_data());
 edx_word(0);eax_word(0);dl_byte(gf1_adlib_control);ax_port(gf1_data_high);outp(current_port(),(int)current_data());
 gf1_leave();flags_end();
}
void gf1_disable_timer2(void){
 B control,mask;
 disable2_begin();
 control=ah_byte(gf1_adlib_control);mask=dl_byte((B)adlib_timer_mask);control=ah_byte(control&0xf7);mask=dl_byte(mask&0xfd);
 gf1_adlib_control=control;*(B*)&adlib_timer_mask=mask;
 eax_word(0);edx_word(0x45);ax_port(gf1_register_select);outp(current_port(),(int)current_data());
 edx_word(0);eax_word(0);dl_byte(gf1_adlib_control);ax_port(gf1_data_high);outp(current_port(),(int)current_data());
 gf1_leave();flags_end();
}
