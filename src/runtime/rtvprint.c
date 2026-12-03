/* Complete pinned CRT CODE section; no authored instructions. */
#include "crtstrm.h"
extern Stream standard_output;
extern int stream_format(Stream *, const char *, void *);
#pragma aux stream_format modify exact [eax ebx edx];
int print_arguments(const char *format, void *cursor) { return stream_format(&standard_output, format, cursor); }
