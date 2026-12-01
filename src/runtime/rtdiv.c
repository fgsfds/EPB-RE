/* Complete pinned CRT CODE section; no authored instructions. */
/* Standard div domain: nonzero divisor and representable signed quotient. */
typedef struct QuotientRemainder { int quotient, remainder; } QuotientRemainder;
QuotientRemainder divide_with_remainder(int numerator, int denominator) {
    QuotientRemainder result;
    result.quotient = numerator / denominator;
    result.remainder = numerator % denominator;
    return result;
}
