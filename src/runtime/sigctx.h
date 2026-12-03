#ifndef EPB_SIGNAL_CONTEXT_H
#define EPB_SIGNAL_CONTEXT_H
/* Original Watcom callback ABI: one int in EAX. For SIGFPE, EDX also
 * carries exception context for ABI-aware handlers. Sentinel pointer
 * values match the original target signal.h and are never called.
 */
typedef void (*SignalHandler)(int);
typedef void (*AbortHandler)(void);
#define SIG_IGN ((SignalHandler)1)
#define SIG_DFL ((SignalHandler)2)
#define SIG_ERR ((SignalHandler)3)
typedef char SignalIntWidthCheck[sizeof(int)==4?1:-1];
typedef char SignalHandlerWidthCheck[sizeof(SignalHandler)==4?1:-1];
typedef char AbortHandlerWidthCheck[sizeof(AbortHandler)==4?1:-1];
#endif
