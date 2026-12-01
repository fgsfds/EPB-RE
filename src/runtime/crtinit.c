/* Callback comparison and installation used by the original CRT startup. */
typedef void (*Callback)(void);

extern Callback current_handler, startup_handler;
extern void default_handler(void), replacement_handler(void);
extern void install_handler(void), finish_initialization(void);
/* The original caller keeps ECX live across installation. EAX/EDX are scratch. */
#pragma aux install_handler modify exact [eax edx];
#pragma aux finish_initialization modify exact [eax edx];

extern Callback pointer_ebx(Callback);
#pragma aux pointer_ebx = parm [ebx] value [ebx] modify exact [];
extern Callback pointer_ecx(Callback);
#pragma aux pointer_ecx = parm [ecx] value [ecx] modify exact [];

int zero_return(void)
{
    return 0;
}

void initialize_callbacks(void);
#pragma aux initialize_callbacks modify exact [eax edx];
void initialize_callbacks(void)
{
    if (current_handler != default_handler) {
        Callback replacement = pointer_ebx(replacement_handler);
        Callback initial = pointer_ecx(default_handler);
        startup_handler = replacement;
        install_handler();
        current_handler = initial;
    }
    finish_initialization();
}
