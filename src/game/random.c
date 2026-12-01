/* Complete random utility CODE; original table and index storage remain.
 * DOS get-time writes all four fields and preserves every GP register except
 * EAX. Even arbitrary byte fields have product <= 255^3 = 16,581,375, so
 * signed products and remainder by the positive 2048 divisor are defined.
 * Index addition is explicitly unsigned before masking to the 2048-byte table.
 * Register selectors below contain no authored instructions.
 */
typedef struct DosTime { unsigned char hour, minute, second, hundredth; } DosTime;
typedef char TimeWidthCheck[sizeof(DosTime)==4?1:-1];
typedef char IndexWidthCheck[sizeof(unsigned)==4?1:-1];
extern unsigned _dos_gettime(DosTime *);
#pragma aux _dos_gettime modify exact [eax];
extern unsigned char RandomTable[2048];
extern unsigned rndindex, sndindex;
extern int eax_int(int);
#pragma aux eax_int = parm [eax] value [eax] modify exact [];
extern int edx_int(int);
#pragma aux edx_int = parm [edx] value [edx] modify exact [];
extern int ebx_int(int);
#pragma aux ebx_int = parm [ebx] value [ebx] modify exact [];
int GetRandomNumberSeed(void) {
 DosTime time;
 int product,divisor;
 _dos_gettime(&time);
 product=eax_int((int)time.second*(int)time.minute);
 product=edx_int((int)time.hundredth*product);
 divisor=ebx_int(2048);
 return product%divisor;
}
void InitializeRandomNumberGenerator(void) {
 DosTime time[2];
 int product,divisor;
 _dos_gettime(&time[0]);
 product=eax_int((int)time[0].minute*(int)time[0].second);
 product=edx_int((int)time[0].hundredth*product);
 divisor=ebx_int(2048);
 rndindex=(unsigned)(product%divisor);
 _dos_gettime(&time[1]);
 product=eax_int((int)time[1].minute*(int)time[1].second);
 product=edx_int((int)time[1].hundredth*product);
 sndindex=(unsigned)(product%divisor);
}
void SetRandomNumberIndex(unsigned index) {rndindex=index;}
unsigned GetRandomNumberIndex(void) {return rndindex;}
unsigned char GameRandom(void) {rndindex=(rndindex+1U)&2047U;return RandomTable[rndindex];}
unsigned char Random(void) {sndindex=(sndindex+1U)&2047U;return RandomTable[sndindex];}
