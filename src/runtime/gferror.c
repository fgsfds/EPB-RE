/* Complete GUS error dispatcher. The unsigned selector preserves native
 * INC wrap for every int. Messages includes original inter-string bytes;
 * each returned offset starts a complete in-bounds NUL-terminated string.
 * The named array is checked byte-for-byte against original CONST.
 */
typedef char ErrorIntWidthCheck[sizeof(int)==4?1:-1];
#pragma data_seg("CONST","DATA")
static const char Messages[]="Ok\000tNo more voices available\000_reBase port not found\000Invalid IRQ - run setgus\000bleInvalid DMA - run setgus\000ck)OS already loaded\000tiCan't unload OS.  Not loaded\000nt No more memory available on UltraSound card\000DMA channel busy (conflict?)\000fouToo many interrupt handlers\000No response from DMA channel\000k)OUltraSound card not found\000nlAnother program is using the UltraSound card\000\000\000\000No more DOS multiplex interrupts\000 (cTimer value must be 1 or 2\000rInvalid or malformed patch\000oOld patch, run update program\000rdDOS error\000\000nFile not found\000mUnknown error";
const char *gf1_error_str(int error) {
 switch((unsigned)error+1u){
 case 1:return Messages+0;
 case 0:return Messages+4;
 case 2:return Messages+32;
 case 3:return Messages+52;
 case 4:return Messages+80;
 case 5:return Messages+108;
 case 6:return Messages+128;
 case 7:return Messages+160;
 case 8:return Messages+204;
 case 9:return Messages+236;
 case 10:return Messages+264;
 case 11:return Messages+296;
 case 12:return Messages+324;
 case 13:return Messages+372;
 case 14:return Messages+408;
 case 15:return Messages+436;
 case 16:return Messages+464;
 case 17:return Messages+496;
 case 18:return Messages+508;
 default:return Messages+524;
 }
}
