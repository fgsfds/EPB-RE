/* Complete historical CRT CODE section, compiled from C. */
typedef struct Stream { unsigned char prefix[12]; unsigned char flags; } Stream;
extern void seek_stream(Stream *, long, int);
#pragma aux seek_stream modify exact [eax ebx edx];
void rewind_stream(Stream *stream) { stream->flags &= 0xcf; seek_stream(stream, 0L, 0); }
