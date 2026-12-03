#ifndef EPB_DOS_REGISTER_BLOCKS_H
#define EPB_DOS_REGISTER_BLOCKS_H
/* Register declarations shared with the adapted AudioLib DPMI source.
 * James R. Dose / Apogee attribution and GPL terms are retained below;
 * the complete license is in src/audio/COPYING. */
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
typedef union Registers {
 struct {unsigned eax,ebx,ecx,edx,esi,edi,cflag;} x;
 struct {unsigned short ax,ax_hi,bx,bx_hi,cx,cx_hi,dx,dx_hi,si,si_hi,di,di_hi;unsigned cflag;} w;
 struct {unsigned char al,ah;unsigned short a_hi;unsigned char bl,bh;unsigned short b_hi;unsigned char cl,ch;unsigned short c_hi;unsigned char dl,dh;unsigned short d_hi;} h;
} Registers;
typedef struct SegmentRegisters {unsigned short es,cs,ss,ds,fs,gs;} SegmentRegisters;
typedef char RegsWidthCheck[sizeof(int)==4 && sizeof(unsigned)==4 && sizeof(unsigned short)==2 && sizeof(Registers)==28 && sizeof(SegmentRegisters)==12 && sizeof(unsigned long)==4 && sizeof(void *)==4?1:-1];
typedef char SignedRegisterWordCheck[((int)0xffffffffUL)==-1 && ((int)0x80000000UL)==(-2147483647-1)?1:-1];
#endif
