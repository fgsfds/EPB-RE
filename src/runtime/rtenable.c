/* Complete native interrupt-enable section. The necessary STI is authored;
 * C supplies RET. Unlike the compiler's _enable intrinsic, no CLD is added.
 * STI's original delayed interrupt recognition, other FLAGS and GP registers
 * remain intact. There is no C instruction before the primitive and no new
 * interrupt masking or stack adjustment. Both instruction bytes are pinned.
 */
extern void set_interrupt_flag(void);
#pragma aux set_interrupt_flag = "sti" modify exact [];
void enable_interrupts(void);
#pragma aux enable_interrupts modify exact [];
void enable_interrupts(void){set_interrupt_flag();}
