/* Complete native GUS digital-pause section. Domain: an initialized digital
 * voice slot 0..31 in the actual 7072-byte (32*221) status array. Its following
 * DMA globals are separate objects and are not included in that extent.
 * No argument validation or larger backing table is invented.
 *
 * The six-byte index multiply and five FLAGS bytes remain authored assembly.
 * PUSHF16/CLI biases ESP by -2; POPF16 restores it by +2. The fixed EBP frame
 * remains valid, all child calls use registers and balance their own stack,
 * and no C access uses ESP-relative storage in the biased interval.
 *
 * AH/DL/DH operations consume initialized byte fields only. The first masked
 * flag publication is explicitly volatile, retaining both native stores.
 * current_voice follows the complete ECX assignment; current_port follows
 * a full EAX zero plus initialized AX assignment. No incoming upper bits
 * are consumed. Other register contracts carry actual initialized values.
 */
typedef char PauseWidthCheck[sizeof(int)==4 && sizeof(unsigned)==4 && sizeof(unsigned short)==2 && sizeof(void *)==4?1:-1];
extern void flags_begin(void),flags_end(void);
#pragma aux flags_begin = "pushf" "cli" modify exact [esp];
#pragma aux flags_end = "popf" modify exact [esp];
extern void gf1_enter1(void),gf1_leave(void);
#pragma aux gf1_enter1 modify exact [];
#pragma aux gf1_leave modify exact [eax];
extern unsigned record_offset(unsigned);
#pragma aux record_offset = "imul ebx,ecx,221" parm [ecx] value [ebx] modify exact [ebx];
extern unsigned current_voice(void);
#pragma aux current_voice = value [ecx] modify exact [];
extern unsigned ecx_voice(unsigned),eax_voice(unsigned),eax_io(unsigned),edx_io(unsigned);
#pragma aux ecx_voice = parm [ecx] value [ecx] modify exact [];
#pragma aux eax_voice = parm [eax] value [eax] modify exact [];
#pragma aux eax_io = parm [eax] value [eax] modify exact [];
#pragma aux edx_io = parm [edx] value [edx] modify exact [];
extern unsigned char ah_flags(unsigned char),dl_flags(unsigned char),dh_flags(unsigned char);
#pragma aux ah_flags = parm [ah] value [ah] modify exact [];
#pragma aux dl_flags = parm [dl] value [dl] modify exact [];
#pragma aux dh_flags = parm [dh] value [dh] modify exact [];
extern unsigned short ax_port(unsigned short);
#pragma aux ax_port = parm [ax] value [ax] modify exact [];
extern unsigned current_port(void);
#pragma aux current_port = value [eax] modify exact [];
extern int outp(unsigned,int);
#pragma aux outp modify exact [eax edx];
extern void dig_change_voice(unsigned,int);
#pragma aux dig_change_voice modify exact [eax edx];
extern unsigned char dig_voice_status[7072];
extern unsigned short gf1_page_register;
void gf1_pause_digital(unsigned);
#pragma aux gf1_pause_digital modify exact [eax];
void gf1_pause_digital(unsigned voice){
 unsigned offset,mode;unsigned char flags,mirror,other;
 ecx_voice(voice);
 voice=current_voice();
 offset=record_offset(voice);
 flags_begin();gf1_enter1();
 flags=ah_flags(dig_voice_status[offset]);
 flags=ah_flags(flags&0xfc);
 mirror=dl_flags(flags);
 *(volatile unsigned char *)&dig_voice_status[offset]=flags;
 eax_io(0);
 mirror=dl_flags(mirror|3);
 ax_port(gf1_page_register);
 dig_voice_status[offset]=mirror;
 outp(current_port(),(int)voice);
 other=dh_flags(dig_voice_status[offset+62]);
 other=dh_flags(other|3);
 voice=eax_voice(voice);
 dig_voice_status[offset+62]=other;
 mode=edx_io(0);
 dig_change_voice(voice,(int)mode);
 gf1_leave();flags_end();
}
