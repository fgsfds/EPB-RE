#ifndef EPB_CRT_STREAM_PREFIX_H
#define EPB_CRT_STREAM_PREFIX_H
/* Prefix view only: the original packed stream record is 26 bytes.
 * No pointer arithmetic or sizeof(Stream) may be used as that stride. */
#pragma pack(1)
typedef struct Stream {
    unsigned char *next;
    unsigned buffered;
    void *buffer;
    union { unsigned word; unsigned char bytes[4]; } flags;
    int descriptor;
} Stream;
#pragma pack()
typedef struct StreamLink { struct StreamLink *next; Stream *stream; } StreamLink;
typedef char StreamPrefixWidthCheck[sizeof(Stream) == 20 ? 1 : -1];
typedef char StreamLinkWidthCheck[sizeof(StreamLink) == 8 ? 1 : -1];
#endif
