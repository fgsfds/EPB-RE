/* Complete pinned floor CODE. The unchanged modf helper writes the integral
 * part before returning its fraction in ST(0). Both functions use stack
 * arguments and preserve all general registers. No authored instructions.
 */
typedef char DoubleWidthCheck[sizeof(double)==8?1:-1];
extern double split_fraction(double,double *);
#pragma aux split_fraction parm [] value [8087] modify exact [];
double rounded_down(double);
#pragma aux rounded_down parm [] value [8087] modify exact [];
double rounded_down(double input) {
 double whole;
 if(split_fraction(input,&whole)<0.0)whole-=1.0;
 return whole;
}
