#ifndef EPB_MATH_CONTEXT_H
#define EPB_MATH_CONTEXT_H
/* Pinned 32-bit Watcom exception ABI. Handlers may update the result.
 * An unhandled record retains a kind in 1..6 and a readable name string.
 */
typedef struct MathError {
    int type;
    const char *name;
    double argument1, argument2, result;
} MathError;
typedef int (*MathHandler)(MathError *);
typedef union Binary64 { double value; unsigned words[2]; } Binary64;
typedef char MathIntWidthCheck[sizeof(int)==4?1:-1];
typedef char MathPointerWidthCheck[sizeof(void *)==4?1:-1];
typedef char MathHandlerWidthCheck[sizeof(MathHandler)==4?1:-1];
typedef char MathDoubleWidthCheck[sizeof(double)==8?1:-1];
typedef char MathErrorWidthCheck[sizeof(MathError)==32?1:-1];
typedef char MathBinaryWidthCheck[sizeof(Binary64)==8?1:-1];
#endif
