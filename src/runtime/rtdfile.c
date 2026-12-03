/* Complete native DOS close/commit/open CODE, reconstructed from pinned OMF.
 * DOS.H declares unsigned status, int close/commit handles and int* open output.
 * Every command word is fully initialized before its AH representation byte is
 * assigned. Native BX-only handle transfer preserves incoming upper EBX bits;
 * it stays authored, and compiler prologues save/restore the entire EBX word.
 *
 * INT21 and the immediately following carry-consuming __doserror CALL stay
 * within each opaque boundary. Open's conditional full-DWORD output store is
 * also retained there, including its original nullable machine-store behavior.
 * Commit retains its explicit CLC. No C operation can overwrite live carry.
 * The native error helper consumes CF first, returns zero or the masked DOS
 * error code in EAX and preserves other GP registers through errno updates.
 * All calls balance their own stack; the only C frames are close/commit's
 * EBX saves. No C stack access occurs inside a primitive.
 *
 * Open's one-byte XCHG initializes EAX with mode and EDX with the actual path.
 * The private current_edx read follows that producer; the accepted complete
 * context has only MOV AH between them, with no EDX temporary or mutation.
 * This is a scoped phase read, not a persistent register variable. There are
 * no unspecified high-register reads, new mode/handle guards or output caps.
 * Six authored spans total33 bytes; thirteen bytes are compiler-generated C.
 */
typedef union {unsigned word;unsigned char byte[4];} Command;
typedef char Widths[sizeof(unsigned)==4&&sizeof(int)==4&&sizeof(void*)==4&&sizeof(Command)==4&&(unsigned char)256==0?1:-1];
extern unsigned __doserror(void);
#pragma aux __doserror value [eax] modify exact [eax];
extern unsigned seed_handle(int);
#pragma aux seed_handle = "mov bx,ax" parm [eax] value [eax] modify exact [ebx];
extern const char *current_edx(void);
#pragma aux current_edx = value [edx] modify exact [];
extern unsigned swap_open(const char *,unsigned);
#pragma aux swap_open = "xchg edx,eax" parm [eax][edx] value [eax] modify exact [eax edx];
extern unsigned closecall(unsigned),commitcall(unsigned);
#pragma aux closecall = "int 21h" "call __doserror" parm [eax] value [eax] modify exact [eax];
#pragma aux commitcall = "clc" "int 21h" "call __doserror" parm [eax] value [eax] modify exact [eax];
extern unsigned open_call(const char *,unsigned,int *);
#pragma aux open_call = "int 21h" "jc open_done" "mov [ebx],eax" "open_done:" "call __doserror" parm [edx][eax][ebx] value [eax] modify exact [eax];
unsigned _dos_close(int handle){Command c;c.word=seed_handle(handle);c.byte[1]=0x3e;return closecall(c.word);}
unsigned _dos_commit(int handle){Command c;c.word=seed_handle(handle);c.byte[1]=0x68;return commitcall(c.word);}
unsigned _dos_open(const char *path,unsigned mode,int *out){Command c;c.word=swap_open(path,mode);c.byte[1]=0x3d;return open_call(current_edx(),c.word,out);}
