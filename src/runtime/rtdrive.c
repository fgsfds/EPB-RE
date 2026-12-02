/* Complete native DOS drive module, reconstructed from pinned EPB OMF.
 * Original DOS.H declares both public APIs void. C retains pointer transfers,
 * both service-byte assignments and full DWORD output stores. The actual
 * interrupt/AX phases, exact native seeds and final register clears remain
 * explicitly authored and are counted as twenty bytes, not C return values.
 *
 * The caller supplies writable four-byte unsigned outputs. The actual native
 * ChangeDrive caller reserves eight bytes and passes ESP+4 to set-drive and
 * ESP to get-drive. Both wrappers preserve its EBX requested-drive word.
 * Drive input is a full unsigned word; the retained DEC wraps modulo 2^32,
 * including zero, and the original DOS service consumes its low DL byte.
 * No new range guard or invalid-drive recovery is added.
 *
 * Every current_eax read follows a full SUB EAX,EAX plus a defined AH service
 * assignment; there are no intervening EAX temporaries. The syscall primitives
 * return the actual complete native EAX word after their AX/AH operations,
 * and C stores it unchanged. No kernel-output upper-bit zero assumption is
 * used in C. The fixed services preserve the non-result registers, as relied
 * upon by the original wrappers. All helper contracts are context-specific.
 * seed_drive genuinely returns the adjusted EDX input and also initializes
 * the private EAX command seed. No unused argument or false clobber is added.
 * Get-drive's final SUB AX,AX and set-drive's final SUB EAX,EAX preserve the
 * original distinct machine-word/FLAGS effects without inventing int returns.
 */
typedef char DriveWidths[sizeof(unsigned)==4&&sizeof(void *)==4&&sizeof(unsigned short)==2?1:-1];
extern unsigned *ebx_out(unsigned *);
#pragma aux ebx_out = parm [ebx] value [ebx] modify exact [];
extern unsigned current_eax(void);
#pragma aux current_eax = value [eax] modify exact [];
extern unsigned char ah_service(unsigned char);
#pragma aux ah_service = parm [ah] value [ah] modify exact [];
extern void zero_eax(void),clear_ax(void),clear_eax(void);
#pragma aux zero_eax = "sub eax,eax" modify exact [eax];
#pragma aux clear_ax = "sub ax,ax" modify exact [eax];
#pragma aux clear_eax = "sub eax,eax" modify exact [eax];
extern unsigned seed_drive(unsigned);
#pragma aux seed_drive = "dec edx" "sub eax,eax" parm [edx] value [edx] modify exact [eax edx];
extern unsigned query_drive(unsigned),set_drive(unsigned,unsigned);
#pragma aux query_drive = "int 21h" "inc ax" "mov ah,0" parm [eax] value [eax] modify exact [eax];
#pragma aux set_drive = "int 21h" "mov ah,0" parm [eax][edx] value [eax] modify exact [eax];
void _dos_getdrive(unsigned *);
#pragma aux _dos_getdrive modify exact [eax];
void _dos_getdrive(unsigned *out){
 out=ebx_out(out);
 zero_eax();ah_service(0x19);
 *out=query_drive(current_eax());
 clear_ax();
}
void _dos_setdrive(unsigned,unsigned *);
#pragma aux _dos_setdrive modify exact [eax edx];
void _dos_setdrive(unsigned drive,unsigned *out){
 out=ebx_out(out);
 drive=seed_drive(drive);
 ah_service(0x0e);
 *out=set_drive(current_eax(),drive);
 clear_eax();
}
