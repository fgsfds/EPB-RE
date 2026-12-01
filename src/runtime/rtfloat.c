/* Complete pinned CRT CODE section; compiler-generated instructions. */
/* Pinned CONST string; its DATA bytes remain the independent input. */
extern const char missing_message[];
extern void fatal_runtime_error(const char *, int);
#pragma aux fatal_runtime_error modify exact [eax edx];
void missing_floating_formats(void) {
    fatal_runtime_error(missing_message, 1);
}
