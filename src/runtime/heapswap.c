/* The allocator tests this control word before acquiring a new region. */
extern unsigned heap_allocation_control;
unsigned exchange_heap_control(unsigned);
#pragma aux exchange_heap_control modify exact [eax];
unsigned exchange_heap_control(unsigned next)
{
    unsigned previous = heap_allocation_control;
    heap_allocation_control = next;
    return previous;
}
