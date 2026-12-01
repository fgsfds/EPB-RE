/* Complete native console wrapper. Preserve every nonzero cached int,
 * clear the original shared cache, and call DOS only when it was zero.
 * The zero cached word initializes every seed bit before C sets the service
 * byte. Only the interrupt itself (two bytes) remains authored assembly.
 * Fresh input is masked to its low byte; cached input is returned unchanged.
 * The original serialized console/cache context is retained.
 */
typedef char DosWidthCheck[sizeof(int)==4 && sizeof(unsigned)==4 && sizeof(char *)==4?1:-1];
typedef union { unsigned word; struct { unsigned char low,high,b2,b3; } bytes; } DosSeed;
typedef char DosSeedSizeCheck[sizeof(DosSeed)==4?1:-1];
extern unsigned eax_seed(unsigned);
#pragma aux eax_seed = parm [eax] value [eax] modify exact [];
extern int _cbyte;
extern unsigned key_dos(unsigned);
#pragma aux key_dos = "int 21h" parm [eax] value [eax] modify exact [eax];
int getche(void){
 int value=_cbyte;
 _cbyte=0;
 if(!value){
  DosSeed seed;
  seed.word=eax_seed((unsigned)value);
  seed.bytes.high=1;
  value=(int)(key_dos(seed.word)&255);
 }
 return value;
}
