#ifndef EPB_SCAN_CONTEXT_H
#define EPB_SCAN_CONTEXT_H
#include "crtstrm.h"
typedef struct ScanContext ScanContext;
/* The native scan engine writes flags[0] before callback dispatch.
 * Restored C does not read the other scratch bytes. */
struct ScanContext {
    int (*read)(ScanContext *);
    void (*unread)(int, ScanContext *);
    union { const unsigned char *text; Stream *stream; } input;
    unsigned char reserved[4];
    unsigned char flags[4];
};
typedef char ScanContextSizeCheck[sizeof(ScanContext)==20?1:-1];
#endif
