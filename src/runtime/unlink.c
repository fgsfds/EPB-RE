/* Complete native DOS path wrapper. The original path is a readable
 * NUL-terminated DOS string. Its full pointer word initializes the EAX seed;
 * ordinary C assigns the service byte while EDX retains the actual path.
 * Six interrupt/carry bytes remain authored assembly. Native DOS errors pass
 * their initialized low word to the unchanged CRT mapper; success returns 0.
 */
typedef char DosWidthCheck[sizeof(int)==4 && sizeof(unsigned)==4 && sizeof(char *)==4?1:-1];
typedef union { unsigned word; struct { unsigned char low,high,b2,b3; } bytes; } DosSeed;
typedef char DosSeedSizeCheck[sizeof(DosSeed)==4?1:-1];
extern unsigned eax_seed(unsigned);
#pragma aux eax_seed = parm [eax] value [eax] modify exact [];
extern const char *edx_path(const char *);
#pragma aux edx_path = parm [edx] value [edx] modify exact [];
extern int path_dos(unsigned,const char *);
#pragma aux path_dos = "int 21h" "rcl eax,1" "ror eax,1" parm [eax] [edx] value [eax] modify exact [eax];
extern unsigned edx_word(unsigned);
#pragma aux edx_word = parm [edx] value [edx] modify exact [];
extern int __set_errno_dos(unsigned);
#pragma aux __set_errno_dos modify exact [eax];
int unlink(const char *path){
 DosSeed seed;int status;unsigned error;
 path=edx_path(path);
 seed.word=eax_seed((unsigned)path);
 seed.bytes.high=0x41;
 status=path_dos(seed.word,path);
 error=edx_word((unsigned)status);
 if(status<0)return __set_errno_dos((unsigned short)error);
 return 0;
}
