/* Watcom intrinsic emits the original interrupt-disable operation. */
extern void _disable(void);
#pragma intrinsic(_disable);

void disable_interrupts(void)
{
    _disable();
}
