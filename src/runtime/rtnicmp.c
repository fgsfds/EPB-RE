/* Complete pinned CRT ASCII case comparison; no authored instructions.
 * Original strnicmp and _strnicmp entries share offset zero.
 * Both byte fields are assigned before every comparison. Upper bytes are
 * initialized from the real pointer word and are never compared or read
 * after a byte update. Only ASCII A..Z are folded; other bytes are retained.
 * Register selectors express initialized pointer/character values only.
 */
typedef union BytePair {
    unsigned word;
    struct {unsigned char low,high,upper0,upper1;} bytes;
} BytePair;
typedef char WordWidthCheck[sizeof(unsigned)==4 && sizeof(char *)==4?1:-1];
extern unsigned eax_word(unsigned);
#pragma aux eax_word = parm [eax] value [eax] modify exact [];
extern const unsigned char *ecx_pointer(const unsigned char *);
#pragma aux ecx_pointer = parm [ecx] value [ecx] modify exact [];
extern int range_int(int);
#pragma aux range_int = parm [ebx] value [ebx] modify exact [];
extern int edx_int(int),eax_int(int);
#pragma aux edx_int = parm [edx] value [edx] modify exact [];
#pragma aux eax_int = parm [eax] value [eax] modify exact [];
extern unsigned esi_word(unsigned);
#pragma aux esi_word = parm [esi] value [esi] modify exact [];
int compare_folded_bounded(const unsigned char *left,const unsigned char *right,unsigned length) {
 BytePair pair;
 pair.word=eax_word((unsigned)left);
 left=ecx_pointer(left);
 length=esi_word(length);
 for(;;) {
  int value;
  if(!length)return 0;
  pair.bytes.low=*left;
  pair.bytes.high=*right;
  value=range_int(pair.bytes.low);
  if(value>='A' && value<='Z')pair.bytes.low+=32;
  value=range_int(pair.bytes.high);
  if(value>='A' && value<='Z')pair.bytes.high+=32;
  if(pair.bytes.low!=pair.bytes.high)return edx_int(pair.bytes.low)-eax_int(pair.bytes.high);
  if(!pair.bytes.high)return 0;
  ++left;++right;--length;
 }
}
