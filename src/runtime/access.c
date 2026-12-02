/* Complete native DOS access wrapper. The path is a readable NUL-terminated
 * DOS string. The zeroed service word and real mode/path register setup are C.
 * A 26-byte authored primitive retains the carry-dependent attribute checks
 * and packed DOS status; those bytes are counted as assembly, never C.
 * Only mode bit1 and attribute bit0 participate in the original write check.
 * The synthetic failure remains AX=0600h with carry set, exactly as native.
 */
typedef char AccessWidthCheck[sizeof(int)==4 && sizeof(unsigned)==4 && sizeof(void *)==4?1:-1];
typedef union {unsigned word;struct {unsigned char low,high,b2,b3;} bytes;} DosSeed;
typedef char AccessSeedSizeCheck[sizeof(DosSeed)==4?1:-1];
extern unsigned eax_word(unsigned);
#pragma aux eax_word = parm [eax] value [eax] modify exact [];
extern const char *edx_path(const char *);
#pragma aux edx_path = parm [edx] value [edx] modify exact [];
extern unsigned access_status(unsigned,const char *,unsigned);
#pragma aux access_status = "int 21h" "jc access_done" "test bl,2" "jz access_done" "test cl,1" "jz access_done" "mov al,0" "mov ah,6" "stc" "access_done:" "sbb ecx,ecx" "mov cx,ax" "mov eax,ecx" parm [eax] [edx] [ebx] value [eax] modify exact [eax ecx];
extern unsigned edx_word(unsigned);
#pragma aux edx_word = parm [edx] value [edx] modify exact [];
extern unsigned ebx_word(unsigned);
#pragma aux ebx_word = parm [ebx] value [ebx] modify exact [];
extern int _dosret0(unsigned,unsigned);
#pragma aux _dosret0 modify exact [eax];
int access(const char *path,int mode){
 DosSeed seed;unsigned packed,code,carry;
 mode=(int)ebx_word((unsigned)mode);
 path=edx_path(path);
 seed.word=eax_word(0);
 seed.bytes.high=0x43;
 packed=access_status(seed.word,path,(unsigned)mode);
 code=ebx_word(packed);
 carry=edx_word(packed);
 code=ebx_word(code&65535);
 carry>>=16;
 return _dosret0(code,carry);
}
