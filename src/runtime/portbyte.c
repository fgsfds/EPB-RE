/* Compiler intrinsics preserve the original port access width. */
extern int inp(unsigned);
extern int outp(unsigned,int);
#pragma intrinsic(inp,outp);
void write_port_byte(unsigned port,unsigned value) {outp(port,(int)value);}
unsigned read_port_byte(unsigned port) {return inp(port);}
