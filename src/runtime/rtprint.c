/* Complete pinned CRT CODE section; no authored instructions. */
#include "crtstrm.h"
extern Stream standard_output;
extern int stream_format(Stream *, const char *, void *);
#pragma aux stream_format modify exact [eax ebx edx];
int print_output(const char *, ...);
#pragma aux print_output parm caller [] modify exact [eax];
int print_output(const char *format, ...) {
    char *arguments = (char *)(&format + 1);
    return stream_format(&standard_output, format, &arguments);
}
