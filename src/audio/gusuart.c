/* Complete pinned GUS UART CODE, reconstructed from EPB.
 * Reset writes the 16-bit control port and then calls the native delay.
 * Its compiled XOR EBX zero-extension establishes ZF=1; outp preserves
 * flags and gf1_delay consumes that state through LOOPNE. The complete
 * section probe retains this implicit native context, not a new delay API.
 */
typedef char UARTWidthCheck[sizeof(unsigned)==4 && sizeof(unsigned short)==2?1:-1];
extern unsigned char uart_init_data;
extern unsigned short gf1_midi_control;
extern unsigned outp(unsigned,unsigned);
#pragma aux outp modify exact [eax edx];
extern void gf1_delay(void);
#pragma aux gf1_delay modify exact [eax];
void gf1_midi_reset(unsigned control);
int uart_init(void) { uart_init_data=1;gf1_midi_reset(3);gf1_midi_reset(0);return 0; }
void gf1_midi_reset(unsigned control) { outp(gf1_midi_control,control);gf1_delay(); }
