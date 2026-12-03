/* A real one-argument callback; its argument is intentionally ignored.
 * The no-argument status function preserves all GP registers except EAX.
 * The compiler supplies the original tail jump without authored code.
 */
#include "mathctx.h"
extern int default_math_status(void);
#pragma aux default_math_status modify exact [eax];
int default_math_callback(MathError *error) { return default_math_status(); }
