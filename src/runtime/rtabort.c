/* Complete pinned CRT abort CODE; ordinary compiler-generated C only.
 * The four-byte __abort vector remains in its native initialized DATA object;
 * it initially points at __terminate and is referenced through its original
 * binding. No replacement DATA or duplicate callback object is allocated.
 *
 * A returning hook must fall through into termination. Calling __terminate
 * explicitly lets the compiler remove the jump into the following definition;
 * do not duplicate its body or declare either function nonreturning.
 * The real fatal helper can return through a handled debugger hook and changes
 * EAX/EDX while preserving EBX/ECX and the other callee-save registers.
 * __terminate saves/restores EDX around status255 and the original message.
 * There are no uninitialized-register selectors or authored instructions.
 */
extern void __fatal_runtime_error(const char *,unsigned);
#pragma aux __fatal_runtime_error parm [eax][edx] modify exact [eax edx];
void __terminate(void);
#pragma aux __terminate modify exact [eax];
extern void (*__abort)(void);
void abort(void) { __abort(); __terminate(); }
void __terminate(void) { __fatal_runtime_error("ABNORMAL TERMINATION\r\n",255); }
