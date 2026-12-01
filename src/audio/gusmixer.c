/* Complete pinned GUS mixer CODE, reconstructed from EPB.
 * Keep each shared mask update and subsequent read observable. The control
 * port is an unsigned word; outp sends the low mask byte to that port.
 * Bit 0 disables line input, bit 2 enables the microphone, and bit 1
 * disables output. Other mask bits are retained by each operation.
 */
typedef char MixerWidthCheck[sizeof(unsigned)==4 && sizeof(unsigned short)==2?1:-1];
extern volatile unsigned char mixer_mask;
extern unsigned short gf1_mix_control;
extern unsigned outp(unsigned,unsigned);
#pragma aux outp modify exact [eax edx];
void gf1_enable_line_in(void){mixer_mask&=0xfe;outp(gf1_mix_control,mixer_mask);}
void gf1_disable_line_in(void){mixer_mask|=1;outp(gf1_mix_control,mixer_mask);}
void gf1_enable_mic_in(void){mixer_mask|=4;outp(gf1_mix_control,mixer_mask);}
void gf1_disable_mic_in(void){mixer_mask&=0xfb;outp(gf1_mix_control,mixer_mask);}
void gf1_enable_output(void){mixer_mask&=0xfd;outp(gf1_mix_control,mixer_mask);}
void gf1_disable_output(void){mixer_mask|=2;outp(gf1_mix_control,mixer_mask);}
