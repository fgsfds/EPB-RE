/* Complete pinned GUS DMA-accounting CODE. The original producer owns
 * exactly this 19-byte packed state. Only the observed total, transferred
 * and mode fields are accessed; the first eight bytes remain opaque.
 * Unsigned subtraction/addition preserves native counter wrap.
 */
#pragma pack(1)
typedef struct DMAState {unsigned char prefix[8];unsigned total,transferred;unsigned char spare;unsigned short mode;} DMAState;
typedef char DMAPrefixWidthCheck[sizeof(DMAState)==19?1:-1];
#pragma pack()
extern DMAState dma_parms;
extern unsigned os_dma_count(int);
#pragma aux os_dma_count modify exact [eax];
extern unsigned short dx_mode(unsigned short);
#pragma aux dx_mode = parm [dx] value [dx] modify exact [];
unsigned gf1_amount_xferred(void) {
 unsigned remaining;
 if(dx_mode(dma_parms.mode)&1)remaining=os_dma_count(0);else remaining=os_dma_count(1);
 if(remaining)dma_parms.transferred+=dma_parms.total-remaining;
 return dma_parms.transferred;
}
