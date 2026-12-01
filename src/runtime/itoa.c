/* Complete native integer formatting section, including its 37-byte alphabet.
 * Domain: radix 2..36 and a writable output of sufficient size (33 bytes
 * suffice for every supported 32-bit value/radix, including signed decimal).
 * Unsigned negation preserves the signed minimum without signed overflow.
 * The 36-byte local holds its sentinel plus at most 32 reversed digits.
 * Six native division/store bytes are explicitly audited as assembly.
 */
typedef char FormatWidthCheck[sizeof(int)==4 && sizeof(unsigned)==4 && sizeof(long)==4 && sizeof(unsigned long)==4 && sizeof(char *)==4?1:-1];
static const char __based(__segname("_CODE")) Alphabet[]="0123456789abcdefghijklmnopqrstuvwxyz";
extern unsigned divide_remainder(unsigned,unsigned *);
#pragma aux divide_remainder = "xor edx,edx" "div dword ptr [ebx]" "mov [ebx],eax" parm [eax] [ebx] value [edx] modify exact [eax edx];
char *utoa(unsigned value,char *output,unsigned radix) {
 char buffer[36];char *next=buffer+1,*dest=output;unsigned quotient;
 buffer[0]=0;
 do { quotient=radix; *next++=Alphabet[divide_remainder(value,&quotient)];value=quotient; } while(value);
 do { *dest++=*--next; } while(*next);
 return output;
}
char *itoa(int value,char *output,unsigned radix) {
 char *start=output;
 if(radix==10 && value<0){value=(int)(0u-(unsigned)value);*output++='-';}
 utoa((unsigned)value,output,radix);return start;
}
