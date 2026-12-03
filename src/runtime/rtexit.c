/* Complete pinned CRT CODE section; compiler-generated instructions. */
typedef void (*ExitCallback)(void);
extern ExitCallback exit_callbacks, interrupt_exit, floating_exit;
extern void process_exit(int);
/* This declaration applies only to the actual DOS process-exit entry. */
#pragma aux process_exit aborts;
void quick_exit(int);
void null_interrupt_exit(void) {}
void exit_program(int status) {
    exit_callbacks();
    interrupt_exit();
    quick_exit(status);
}
void quick_exit(int status) {
    interrupt_exit();
    floating_exit();
    process_exit(status);
}
