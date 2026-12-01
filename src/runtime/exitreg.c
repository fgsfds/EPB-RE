/* Publish the callback entry before advancing the shared CRT count. */
typedef void (*ExitCallback)(void);
extern volatile unsigned exit_count;
extern ExitCallback volatile exit_entries[33];
extern ExitCallback volatile exit_dispatch;
extern void run_exit_handlers(void);

extern ExitCallback callback_ebx(ExitCallback);
#pragma aux callback_ebx = parm [ebx] value [ebx] modify exact [];
extern ExitCallback callback_edx(ExitCallback);
#pragma aux callback_edx = parm [edx] value [edx] modify exact [];
extern unsigned in_ecx(unsigned);
#pragma aux in_ecx = parm [ecx] value [ecx] modify exact [];
extern unsigned in_edx(unsigned);
#pragma aux in_edx = parm [edx] value [edx] modify exact [];
extern unsigned in_eax(unsigned);
#pragma aux in_eax = parm [eax] value [eax] modify exact [];

int register_exit_handler(ExitCallback callback)
{
    ExitCallback saved = callback_ebx(callback);
    ExitCallback dispatcher = callback_edx(run_exit_handlers);
    unsigned count = in_ecx(exit_count);
    exit_dispatch = dispatcher;
    if ((int)count < 32) {
        unsigned result = in_eax(count) ^ count;
        unsigned next = in_edx(count + 1);
        exit_entries[count + 1] = saved;
        exit_count = next;
        return result;
    }
    return -1;
}
