/* Complete EPB Ultrasound environment parser, reconstructed from pinned OMF.
 * The caller supplies eight writable bytes. Bytes 0..1 remain untouched.
 * Parsed values deliberately truncate to unsigned 16/8-bit fields; success
 * checks the truncated fields, without adding range or syntax validation.
 * Original ULTRASND text, its relocated pointer and parser cursor stay owned
 * by the native module. A missing variable leaves the output untouched.
 */
#pragma pack(1)
typedef struct UltraConfig {unsigned char prefix[2];unsigned short port;unsigned char irq,midi_irq,dma_secondary,dma_primary;} UltraConfig;
typedef char UltraWordWidthCheck[sizeof(unsigned short)==2 && sizeof(long)==4?1:-1];
typedef char UltraConfigWidthCheck[sizeof(UltraConfig)==8?1:-1];
#pragma pack()
extern const char *ultrasnd;
extern char *ustr;
extern char *getenv(const char *);
#pragma aux getenv modify exact [eax];
extern long strtol(const char *,char **,int);
#pragma aux strtol modify exact [eax ebx edx];
int GetUltraCfg(UltraConfig *config) {
 ustr=getenv(ultrasnd);if(!ustr)return 0;
 config->port=(unsigned short)strtol(ustr,&ustr,16);if(*ustr==',')++ustr;
 config->dma_primary=(unsigned char)strtol(ustr,&ustr,10);if(*ustr==',')++ustr;
 config->dma_secondary=(unsigned char)strtol(ustr,&ustr,10);if(*ustr==',')++ustr;
 config->irq=(unsigned char)strtol(ustr,&ustr,10);if(*ustr==',')++ustr;
 config->midi_irq=(unsigned char)strtol(ustr,&ustr,10);
 return config->port && config->dma_secondary && config->dma_primary && config->irq && config->midi_irq;
}
