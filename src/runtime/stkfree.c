/* Capture the entry stack pointer before reading the CRT stack boundary.
 * These register-only declarations emit no handwritten instructions. */
extern unsigned volatile stack_low;
extern unsigned current_stack(void);
#pragma aux current_stack = value [esp] modify exact [];
extern unsigned in_eax(unsigned);
#pragma aux in_eax = parm [eax] value [eax] modify exact [];

unsigned stack_available(void)
{
    return in_eax(current_stack()) - stack_low;
}
