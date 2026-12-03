/* Complete native Pentium FDIV diagnostic. The four C word stores create the
 * actual binary64 operands4195835.0 and3145727.0 in a16-byte stack object.
 * Volatile writes ensure physical initialization; no FPU instruction executes
 * before the original _real87>=3 guard. The1e-8 comparison and bit0 publication
 * remain compiler C, preserving every other __chipbug bit.
 *
 * hardware_residual is an inline borrowed-frame primitive, not an ordinary
 * CALL: at its only site, the compiler has allocated exactly16 bytes at ESP.
 * Every byte is initialized: denominator at+0/+4, numerator at+8/+12. No other
 * C temporaries, saved GP registers or intervening calls occupy this frame.
 * The primitive reads these real operands, changes no GP register/ESP and
 * leaves one result in ST(0), with a peak of three x87 entries. C immediately
 * consumes that result in its native comparison; the final ADD ESP,16 balances
 * allocation on both returning paths. Existing x87 fault/status continuations
 * remain intact; no clearing, retries or new hardware assumptions are added.
 *
 * Retaining the17-byte cached arithmetic sequence prevents compiler folding
 * or substitution of memory-operand arithmetic in this hardware diagnostic.
 * The complete code/source pins also freeze its private frame contract.
 * Original XI priority3 startup registration remains in its native owner;
 * this translation unit supplies only the same public CODE and pinned CONST.
 */
typedef char OperandWidths[sizeof(unsigned)==4 && sizeof(double)==8 ? 1 : -1];
extern unsigned char _real87,__chipbug;
typedef struct {volatile unsigned low,high;} Operand;
extern double hardware_residual(void);
#pragma aux hardware_residual = "fld qword ptr [esp+8]" "fld st(0)" "fld qword ptr [esp]" "fxch st(1)" "fdiv st,st(1)" "fmulp st(1),st" "fsubp st(1),st" value [8087] modify exact [];
void verify_pentium_fdiv_bug(void){
 struct {Operand denominator,numerator;} operands;
 typedef char FrameWidth[sizeof(operands)==16 ? 1 : -1];
 operands.numerator.low=0xc0000000U;operands.numerator.high=0x4150017eU;
 operands.denominator.low=0x80000000U;operands.denominator.high=0x4147ffffU;
 if((int)_real87>=3 && hardware_residual()>1e-8)__chipbug|=1;
}
