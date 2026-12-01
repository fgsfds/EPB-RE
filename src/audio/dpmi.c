/* EPB adaptation, 2026-12-01: preserve original Regs/SegRegs storage,
 * use the audited interrupt ABI and unsigned region-address subtraction.
 * All seven entries and their shared fallthroughs remain exact. The one
 * authored selector store is audited as seven assembly bytes, not C.
 * Original James R. Dose / Apogee notices and GPL terms follow below.
 */
#define FP_OFF(p) ((unsigned)(p))
typedef union Registers {
 struct {unsigned eax,ebx,ecx,edx,esi,edi,cflag;} x;
 struct {unsigned short ax,ax_hi,bx,bx_hi,cx,cx_hi,dx,dx_hi,si,si_hi,di,di_hi;unsigned cflag;} w;
 struct {unsigned char al,ah;unsigned short a_hi;unsigned char bl,bh;unsigned short b_hi;unsigned char cl,ch;unsigned short c_hi;unsigned char dl,dh;unsigned short d_hi;} h;
} Registers;
typedef struct SegmentRegisters {unsigned short es,cs,ss,ds,fs,gs;} SegmentRegisters;
typedef char RegsWidthCheck[sizeof(Registers)==28 && sizeof(SegmentRegisters)==12 && sizeof(unsigned long)==4 && sizeof(void *)==4?1:-1];
extern Registers Regs;
extern SegmentRegisters SegRegs;
extern int int386(int,Registers *,Registers *);
#pragma aux int386 modify exact [eax ebx edx];
extern int int386x(int,Registers *,Registers *,SegmentRegisters *);
#pragma aux int386x modify exact [eax ebx ecx edx];
extern unsigned short FP_SEG(const void __far *);
#pragma aux FP_SEG = parm caller [eax dx] value [dx] modify exact [];

enum {DPMI_Error=-1,DPMI_Ok=0};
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
/**********************************************************************
   module: DPMI.C

   author: James R. Dose
   date:   April 8, 1994

   Functions for performing DPMI calls.

   (c) Copyright 1994 James R. Dose.  All Rights Reserved.
**********************************************************************/


#define TRUE  ( 1 == 1 )
#define FALSE ( !TRUE )





/*---------------------------------------------------------------------
   Function: DPMI_GetRealModeVector

   Returns the vector of a real mode interrupt.
---------------------------------------------------------------------*/

unsigned long DPMI_GetRealModeVector
   (
   int num
   )

   {
   unsigned long vector;

   Regs.x.eax = 0x0200;
   Regs.h.bl  = num;
   int386( 0x31, &Regs, &Regs );

   vector   = Regs.w.cx & 0xffff;
   vector <<= 16;
   vector  |= Regs.w.dx & 0xffff;

   return( vector );
   }


/*---------------------------------------------------------------------
   Function: DPMI_SetRealModeVector

   Sets the vector of a real mode interrupt.
---------------------------------------------------------------------*/

void DPMI_SetRealModeVector
   (
   int num,
   unsigned long vector
   )

   {
   Regs.x.eax = 0x0201;
   Regs.h.bl  = num;
   Regs.w.dx = vector & 0xffff;
   Regs.w.cx = ( vector >> 16 ) & 0xffff;

   int386( 0x31, &Regs, &Regs );
   }


/*---------------------------------------------------------------------
   Function: DPMI_CallRealModeFunction

   Performs a call to a real mode function.
---------------------------------------------------------------------*/

extern void store_selector(unsigned short);
#pragma aux store_selector = "mov word ptr SegRegs,dx" parm [dx] modify exact [];
extern unsigned eax_word(unsigned);
#pragma aux eax_word = parm [eax] value [eax] modify exact [];
extern SegmentRegisters *ecx_segments(SegmentRegisters *);
#pragma aux ecx_segments = parm [ecx] value [ecx] modify exact [];
int DPMI_CallRealModeFunction(void *callregs) {
 unsigned short segment;
 unsigned interrupt_number;SegmentRegisters *segments;
 Regs.w.ax=0x301;Regs.h.bl=0;Regs.h.bh=0;Regs.w.cx=0;
 segment=FP_SEG(callregs);segments=ecx_segments(&SegRegs);
 interrupt_number=eax_word(0x31);Regs.x.edi=(unsigned)callregs;
 store_selector(segment);int386x(interrupt_number,&Regs,&Regs,segments);
 return Regs.x.cflag?-1:0;
}

/*---------------------------------------------------------------------
   Function: DPMI_LockMemory

   Locks a region of memory to keep the virtual memory manager from
   paging the region out.
---------------------------------------------------------------------*/

int DPMI_LockMemory
   (
   void *address,
   unsigned length
   )

   {
   unsigned linear;

   // Thanks to DOS/4GW's zero-based flat memory model, converting
   // a pointer of any type to a linear address is trivial.

   linear = (unsigned) address;

   // DPMI Lock Linear Region
   Regs.w.ax = 0x600;

   // Linear address in BX:CX
   Regs.w.bx = (linear >> 16);
   Regs.w.cx = (linear & 0xFFFF);

   // Length in SI:DI
   Regs.w.si = (length >> 16);
   Regs.w.di = (length & 0xFFFF);

   int386 (0x31, &Regs, &Regs);

   // Return 0 if can't lock
   if ( Regs.w.cflag )
      {
      return( DPMI_Error );
      }

   return ( DPMI_Ok );
   }


/*---------------------------------------------------------------------
   Function: DPMI_LockMemoryRegion

   Locks a region of memory to keep the virtual memory manager from
   paging the region out.
---------------------------------------------------------------------*/

int DPMI_LockMemoryRegion
   (
   void *start,
   void *end
   )

   {
   int status;

   status = DPMI_LockMemory( start, (unsigned)end - (unsigned)start );

   return( status );
   }


/*---------------------------------------------------------------------
   Function: DPMI_UnlockMemory

   Unlocks a region of memory that was previously locked.
---------------------------------------------------------------------*/

int DPMI_UnlockMemory
   (
   void *address,
   unsigned length
   )

   {
   unsigned linear;

   // Thanks to DOS/4GW's zero-based flat memory model, converting
   // a pointer of any type to a linear address is trivial.

   linear = (unsigned) address;

   // DPMI Unlock Linear Region
   Regs.w.ax = 0x601;

   // Linear address in BX:CX
   Regs.w.bx = (linear >> 16);
   Regs.w.cx = (linear & 0xFFFF);

   // Length in SI:DI
   Regs.w.si = (length >> 16);
   Regs.w.di = (length & 0xFFFF);

   int386 (0x31, &Regs, &Regs);

   // Return 0 if can't unlock
   if ( Regs.w.cflag )
      {
      return( DPMI_Error );
      }

   return ( DPMI_Ok );
   }


/*---------------------------------------------------------------------
   Function: DPMI_UnlockMemoryRegion

   Unlocks a region of memory that was previously locked.
---------------------------------------------------------------------*/

int DPMI_UnlockMemoryRegion
   (
   void *start,
   void *end
   )

   {
   int status;

   status = DPMI_UnlockMemory( start, (unsigned)end - (unsigned)start );

   return( status );
   }
