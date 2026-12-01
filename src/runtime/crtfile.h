#ifndef EPB_CRT_BUFFERED_STREAM_H
#define EPB_CRT_BUFFERED_STREAM_H
/* Complete 26-byte packed record: the shared prefix is 20 bytes.
 * Capacity and the embedded fallback buffer are recovered from pinned accesses. */
#include "crtstrm.h"
typedef struct BufferedStream { Stream state; unsigned capacity; unsigned char tiny[2]; } BufferedStream;
typedef char BufferedStreamWidthCheck[sizeof(BufferedStream)==26?1:-1];
#endif
