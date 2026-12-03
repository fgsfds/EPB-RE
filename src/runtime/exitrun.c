/* Run registered CRT exit callbacks in reverse order, once. Count and offset
 * survive callbacks; the EAX callback value is initialized on each iteration. */
typedef void (*ExitCallback)(void);
extern volatile unsigned exit_count;
extern ExitCallback volatile exit_entries[33];

extern void set_count(unsigned);
#pragma aux set_count = parm [ebx] modify exact [];
extern unsigned get_count(void);
#pragma aux get_count = value [ebx] modify exact [];
extern void set_offset(unsigned);
#pragma aux set_offset = parm [edx] modify exact [];
extern unsigned get_offset(void);
#pragma aux get_offset = value [edx] modify exact [];
extern void set_callback(ExitCallback);
#pragma aux set_callback = parm [eax] modify exact [];
extern ExitCallback get_callback(void);
#pragma aux get_callback = value [eax] modify exact [];

void run_exit_handlers(void)
{
    ExitCallback volatile selected;
    set_count(exit_count);
    if (get_count() != 33) {
        exit_count = 33;
        set_offset(get_count() << 2);
        for (;;) {
            if (!get_offset())
                break;
            set_callback(*(ExitCallback volatile *)
                ((unsigned char *)exit_entries + get_offset()));
            set_offset(get_offset() - 4);
            selected = get_callback();
            set_count(get_count() - 1);
            selected();
        }
    }
}
