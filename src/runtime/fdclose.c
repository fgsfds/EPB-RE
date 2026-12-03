/* Validate the original signed descriptor range before the CRT tail call. */
extern unsigned nfiles;
extern int close_descriptor(int);
#pragma aux close_descriptor modify exact [eax];
extern void set_errno(int);
#pragma aux set_errno modify exact [eax];

int checked_close(int descriptor)
{
    if (descriptor >= 0 && (unsigned)descriptor <= nfiles)
        return close_descriptor(descriptor);
    set_errno(4);
    return -1;
}
