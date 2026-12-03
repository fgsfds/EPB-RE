/* Complete pinned CRT CODE section; compiler-generated instructions. */
/* Keep the ordinary call declaration: the original CALL is retained.
 * The native callee reaches DOS termination and has no normal return. */
extern void do_exit_with_message(const char *, int);
/* The native hook receives offset/selector and preserves EBX/ECX. */
extern int enter_debugger(const char __far *);
#pragma aux enter_debugger parm [eax dx] value [eax] modify exact [eax edx];
void exit_with_message(const char *message, int status) {
    do_exit_with_message(message,status);
}
void fatal_runtime_error(const char *message, int status) {
    /* A handled debugger hook returns to the caller. */
    if (!enter_debugger((const char __far *)message)) do_exit_with_message(message,status);
}
