/* Complete native GUS recording-rate control. Domain: the signed 32-bit
 * interpretation of ((unsigned)rate << 4) is nonzero, as required by the
 * original IDIV. Unsigned shifting models the native wrap without C overflow.
 * Its positive numerator bounds the quotient/subtraction even for negative
 * divisors; the final unsigned-char conversion retains the low timer byte.
 *
 * record_begin explicitly changes ESP by -2 for the native 16-bit FLAGS word,
 * disables interrupts, calls the native semaphore entry, and initializes
 * EAX=0 / EDX=48h. flags_end restores that word and ESP by +2. All intervening
 * C accesses use globals/registers, with no ESP-relative local/argument access;
 * an EBP frame remains fixed, every child call balances its own stack, and
 * every normal path reaches the paired restore before the epilogue.
 * The two complete authored spans (15+2 bytes) are counted as assembly.
 *
 * current_port reads EAX only after full zero plus initialized AX assignment.
 * current_data reads EDX only after the explicit command producer, or full
 * zero plus initialized DL assignment. No incoming upper bits are consumed.
 */
typedef char RecordingWidthCheck[sizeof(int)==4 && sizeof(unsigned)==4 && sizeof(unsigned short)==2 && sizeof(void *)==4?1:-1];
extern void gf1_enter1(void),gf1_leave(void);
#pragma aux gf1_enter1 modify exact [];
#pragma aux gf1_leave modify exact [eax];
extern unsigned record_begin(void);
#pragma aux record_begin = "pushf" "cli" "call gf1_enter1" "xor eax,eax" "mov edx,48h" value [eax] modify exact [eax edx esp];
extern void flags_end(void);
#pragma aux flags_end = "popf" modify exact [esp];
extern unsigned eax_io(unsigned),edx_io(unsigned);
#pragma aux eax_io = parm [eax] value [eax] modify exact [];
#pragma aux edx_io = parm [edx] value [edx] modify exact [];
extern unsigned char bl_timer(unsigned char),dl_data(unsigned char);
#pragma aux bl_timer = parm [bl] value [bl] modify exact [];
#pragma aux dl_data = parm [dl] value [dl] modify exact [];
extern unsigned short ax_port(unsigned short);
#pragma aux ax_port = parm [ax] value [ax] modify exact [];
extern unsigned current_port(void),current_data(void);
#pragma aux current_port = value [eax] modify exact [];
#pragma aux current_data = value [edx] modify exact [];
extern int outp(unsigned,int);
#pragma aux outp modify exact [eax edx];
extern unsigned short gf1_register_select,gf1_data_high;
void gf1_set_record_rate(int);
#pragma aux gf1_set_record_rate modify exact [eax];
void gf1_set_record_rate(int rate){
 unsigned char timer=bl_timer((unsigned char)(9878400/(int)((unsigned)rate<<4)-2));
 record_begin();
 ax_port(gf1_register_select);
 outp(current_port(),(int)current_data());
 eax_io(0);
 edx_io(0);
 ax_port(gf1_data_high);
 dl_data(timer);
 outp(current_port(),(int)current_data());
 gf1_leave();flags_end();
}
