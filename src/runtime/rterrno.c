/* Complete pinned CRT CODE section; no authored instructions. */
extern int *errno_address(void);
#pragma aux errno_address modify exact [eax];
extern int *doserrno_address(void);
#pragma aux doserrno_address modify exact [eax];
void store_errno(int);
#pragma aux store_errno modify exact [eax];
void error_13(void) { store_errno(13); }
void store_errno(int value) { *errno_address() = value; }
void error_14(void) { store_errno(14); }
int fail_error_9(void) { store_errno(9); return -1; }
void store_doserrno(int value) { *doserrno_address() = value; }
