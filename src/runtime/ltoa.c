/* Complete native integer formatting section, including its 37-byte alphabet.
 * Domain: radix 2..36 and a writable output of sufficient size (33 bytes
 * suffice for every supported 32-bit value/radix, including signed decimal).
 * Unsigned negation preserves the signed minimum without signed overflow.
 * The 36-byte local holds its sentinel plus at most 32 reversed digits.
 * Six native division/store bytes are explicitly audited as assembly.
 */
typedef char FormatWidthCheck[sizeof(int)==4 && sizeof(unsigned)==4 && sizeof(long)==4 && sizeof(unsigned long)==4 && sizeof(char *)==4?1:-1];
static const char __based(__segname("_CODE")) Alphabet[]="0123456789abcdefghijklmnopqrstuvwxyz";
extern unsigned divide_quotient(unsigned,unsigned *);
#pragma aux divide_quotient = "xor edx,edx" "div dword ptr [ebx]" "mov [ebx],edx" parm [eax] [ebx] value [eax] modify exact [eax edx];
char *ultoa(unsigned long value,char *output,unsigned radix) {
 char buffer[36];char *next=buffer+1,*dest=output;unsigned remainder;
 buffer[0]=0;
 do { remainder=radix; value=divide_quotient(value,&remainder);*next++=Alphabet[remainder]; } while(value);
 do { *dest++=*--next; } while(*next);
 return output;
}
char *ltoa(long value,char *output,unsigned radix) {
 char *start=output;
 if(radix==10 && value<0){value=(long)(0ul-(unsigned long)value);*output++='-';}
 ultoa((unsigned long)value,output,radix);return start;
}
