/* Complete native variadic stream-format wrapper. The argument cursor uses
 * the pinned Watcom 10.5 flat stack ABI: STDARG.H rounds each slot to int
 * width; format is already one four-byte slot. The callee consumes a
 * pointer to the live cursor synchronously before this frame is released.
 */
#include "crtstrm.h"
typedef char FilePrintWordWidthCheck[sizeof(int)==4 && sizeof(char *)==4?1:-1];
extern int stream_format(Stream *,const char *,void *);
#pragma aux stream_format modify exact [eax ebx edx];
int print_file(Stream *,const char *,...);
#pragma aux print_file parm caller [] modify exact [eax];
int print_file(Stream *stream,const char *format,...) {
    char *arguments=(char *)(&format+1);
    return stream_format(stream,format,&arguments);
}
