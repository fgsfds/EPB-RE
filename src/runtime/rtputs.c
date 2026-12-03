/* Complete pinned CRT CODE section; no authored instructions. */
#include "crtstrm.h"
extern Stream standard_output;
extern int write_string(const char *, Stream *);
#pragma aux write_string modify exact [eax edx];
extern int write_character(int, Stream *);
#pragma aux write_character modify exact [eax edx];
int print_line(const char *text) {
    int count = write_string(text, &standard_output);
    if (count != -1) {
        int result = write_character(10, &standard_output);
        if (result == 10) return (int)((unsigned)count + 1U);
        return result;
    }
    return count;
}
