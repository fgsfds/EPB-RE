/* Complete native GUS/MIDI interrupt services. The compiler implements
 * PUSHAD, saved DS/ES/FS/GS, EBP frame, CLD, __GETDS and IRETD via the actual
 * __interrupt __loadds ABI; these are not hand-authored instruction strings.
 * Both returning branches restore the interrupted context. Reentrant entries
 * publish pending bits; the owning entry drains them before releasing its
 * semaphore. Volatile scalar accesses retain the native reads/stores, including
 * discarded post-increment/decrement values; unsigned arithmetic wraps.
 *
 * ax_irq receives an initialized byte widened to AX; its returned halfword is
 * then widened to the full os_eoi argument. No incoming upper EAX bits escape.
 * synchronize_es changes ES to DS, with no GPR changes or net stack movement.
 * The small memory model permits its truthful ES clobber (flat rejects E1122).
 * __GETDS has already established DS; every subsequent C access is DS-relative,
 * and the compiler-generated interrupt epilogue restores the original ES.
 * Both two-byte DS-to-ES copies remain authored assembly. The four-byte local
 * MIDI semaphore initializer matches the retained native DATA; no new storage
 * or enlarged domain is introduced. No nonreturning child contract is assumed.
 */
typedef char IrqWidths[sizeof(unsigned)==4 && sizeof(unsigned short)==2 && sizeof(unsigned char)==1?1:-1];
extern unsigned short ax_irq(unsigned short);
#pragma aux ax_irq = parm [ax] value [ax] modify exact [];
extern void synchronize_es(void);
#pragma aux synchronize_es = "push ds" "pop es" modify exact [es];
extern unsigned char gf1_irq,midi_irq;
extern volatile unsigned short gf1_semaphore,gf1_flags;
volatile unsigned midi_semaphore=0;
extern void os_eoi(unsigned),process_interrupt(void),process_midi_interrupt(void);
void __interrupt __loadds gf1_irq_service(void){
 os_eoi(ax_irq(gf1_irq));
 if(gf1_semaphore)gf1_flags|=2;
 else {
  gf1_semaphore++;synchronize_es();
  do {gf1_flags&=0xfffd;process_interrupt();}while(gf1_flags&2);
  gf1_semaphore--;
 }
}
void __interrupt __loadds midi_irq_service(void){
 os_eoi(ax_irq(midi_irq));
 if(midi_semaphore)gf1_flags|=8;
 else {
  midi_semaphore++;synchronize_es();
  do {gf1_flags&=0xfff7;process_midi_interrupt();}while(gf1_flags&8);
  midi_semaphore--;
 }
}
