/*
Copyright (C) 1994-1995 Apogee Software, Ltd.

This program is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

*/


/* EPB adaptation of the modern MACT math reconstruction at Duke revision
 * 69037cb710a2017f55da983754fc72e225789cc0, src/mact/mathutil.c.
 * The preserved src/mact/include/watcom.h and rt_sqrt.h supply the fixed
 * arithmetic and square-root idioms. Historical MACT source identity is not
 * asserted. GPL text: ../audio/COPYING.
 *
 * Inputs and results are32-bit words. Signed shifts and unsigned-to-signed
 * conversion follow the checked Watcom two's-complement model. All distance
 * sums, angle adjustments and rescaling wrap through unsigned arithmetic.
 * HP reuses its three actual scaled coordinates; angle and ratio remain
 * separate values, and every quadrant assigns angle before it is consumed.
 *
 * absolute preserves the wrapped INT_MIN bit pattern; it does not assume a
 * nonnegative result. Its CDQ produces the EDX sign word before XOR/SUB.
 * rounded_mul forms the signed64-bit product in EDX:EAX, adds8000h with carry
 * and returns bits16..47. ratio16 sign-extends and shifts the full numerator
 * before IDIV; zero-divisor and quotient-overflow faults stay native, including
 * extreme-axis cases. The(0,0) angle return bypasses division as before.
 *
 * root16 consumes the initialized sum in ECX. Both subtract/borrow phases,
 * shifts, fixed mask constants and32-bit remainder truncation are preserved
 * for all input bit patterns. In particular, large remainders can lose high
 * bits in the second phase. The final NOP is explicit in the donor header.
 * The four literal helpers touch no memory/ESP and declare every GP output;
 * their carry/borrow uses are internal and immediate. C supplies the native
 * saved registers and the real4-byte absolute-value home in ArcTangentAppx.
 */
typedef long S;
typedef unsigned long U;
typedef char Widths[sizeof(S)==4&&sizeof(U)==4&&sizeof(int)==4&&sizeof(void*)==4&&(unsigned char)~0U==255&&(S)0xffffffffUL==-1L&&(-1L>>1)==-1L?1:-1];
extern S absolute(S),rounded_mul(S,S),ratio16(S,S);
#pragma aux absolute = "cdq" "xor eax,edx" "sub eax,edx" parm nomemory [eax] value [eax] modify exact nomemory [eax edx];
#pragma aux rounded_mul = "imul ebx" "add eax,8000h" "adc edx,0" "shrd eax,edx,16" parm nomemory [eax][ebx] value [eax] modify exact nomemory [eax edx];
#pragma aux ratio16 = "cdq" "shld edx,eax,16" "shl eax,16" "idiv ebx" parm nomemory [eax][ebx] value [eax] modify exact nomemory [eax edx];
extern U root16(U);
#pragma aux root16 = "xor eax,eax" "mov ebx,40000000h" \
 "root_a: mov edx,ecx" "sub edx,ebx" "jb root_no_a" "sub edx,eax" "jb root_no_a" \
 "mov ecx,edx" "shr eax,1" "or eax,ebx" "shr ebx,2" "jnz root_a" "jz root_b_start" \
 "root_no_a: shr eax,1" "shr ebx,2" "jnz root_a" \
 "root_b_start: mov ebx,4000h" "shl eax,16" "shl ecx,16" \
 "root_b: mov edx,ecx" "sub edx,ebx" "jb root_no_b" "sub edx,eax" "jb root_no_b" \
 "mov ecx,edx" "shr eax,1" "or eax,ebx" "shr ebx,2" "jnz root_b" "jmp root_done" \
 "root_no_b: shr eax,1" "shr ebx,2" "jnz root_b" "root_done: nop" \
 parm nomemory [ecx] value [eax] modify exact nomemory [eax ebx ecx edx];
S FindDistance2D(S dx,S dy){
 S t;dx=absolute(dx);dy=absolute(dy);
 if(dy==0)return dx;if(dx==0)return dy;
 if(dx<dy){dx^=dy;dy=dx^dy;dx^=dy;}
 t=(S)((U)dy+(U)(dy>>1));
 return (S)((U)dx-(U)(dx>>5)-(U)(dx>>7)+(U)(t>>2)+(U)(t>>6));
}
S FindDistance3D(S dx,S dy,S dz){
 S t;dx=absolute(dx);dy=absolute(dy);dz=absolute(dz);
 if(dx<dy){dx^=dy;dy=dx^dy;dx^=dy;}
 if(dx<dz){dx^=dz;dz^=dx;dx^=dz;}
 t=(S)((U)dy+(U)dz);
 return (S)((U)dx-(U)(dx>>4)+(U)(t>>2)+(U)(t>>3));
}
S FindDistance3D_HP(S x,S y,S z) {
 x>>=5;y>>=5;z>>=5;
 x=rounded_mul(x,x);
 y=rounded_mul(y,y);
 z=rounded_mul(z,z);
 return (S)(root16((U)x+(U)y+(U)z)<<5);
}
S ArcTangentAppx(S dx,S dy) {
 S absdx,absdy,angle,ratio;
 if (!(dx||dy))return 0;
 absdx=absolute(dx);
 absdy=absolute(dy);
 if (absdx>=absdy)ratio=ratio16(absdy,absdx);
 else ratio=ratio16(absdx,absdy);
 if (dx>=0) {
  if (dy>=0) {
   if (absdx>=absdy)angle=ratio;
   else angle=(S)(0x20000UL-(U)ratio);
  } else {
   if (absdx>=absdy)angle=(S)(0x80000UL-(U)ratio);
   else angle=(S)(0x60000UL+(U)ratio);
  }
 } else {
  if (dy>=0) {
   if (absdx>=absdy)angle=(S)(0x40000UL-(U)ratio);
   else angle=(S)(0x20000UL+(U)ratio);
  } else {
   if (absdx>=absdy)angle=(S)(0x40000UL+(U)ratio);
   else angle=(S)(0x60000UL-(U)ratio);
  }
 }
 return rounded_mul(angle,256)&2047;
}
