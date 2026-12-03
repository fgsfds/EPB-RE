//-------------------------------------------------------------------------
/*
Copyright (C) 1996, 2003 - 3D Realms Entertainment

This file is NOT part of Duke Nukem 3D version 1.5 - Atomic Edition
However, it is either an older version of a file that is, or is
some test code written during the development of Duke Nukem 3D.
This file is provided purely for educational interest.

Duke Nukem 3D is free software; you can redistribute it and/or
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

Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms
*/
//-------------------------------------------------------------------------

/* EPB adaptation of abedegno/duke3d-1.3d revision
 * 69037cb710a2017f55da983754fc72e225789cc0, src/mact/penttime/penttime.c.
 * This is a modern reconstruction, not historical source identity.
 * GPL text: ../audio/COPYING. Compiler declarations replace donor headers.
 *
 * Constants form one packed82-byte native CONST allocation: message34 and
 * six real binary64 operands, all referenced at their original offsets.
 * Three2^32 fields preserve the separate Init/Cycles/Time literal owners.
 * The24-byte BSS consists of frequency, high/low words, and overhead; complete
 * native definitions/extents are retained, without additional storage.
 *
 * Init owns a108-byte live frame: ten samples at0..79, an initialized integer
 * conversion pair at80..87, work at88..95, total at96..103 and ticks at104.
 * Every sample is assigned before summation. Timer count is volatile unsigned,
 * matching TIME_AddTimer's live counter contract; ten ticks are polled exactly.
 * The counter remains alive through TIME_RemoveTimer. Failure/missed ticks can
 * keep the native loop running; no timeout or successful registration is assumed.
 * ServiceEvents is a native RET, with no GP/FPU/memory effects of its own.
 *
 * begin_scaled_word pushes FILD(conversion)*2^32 on an otherwise empty x87
 * stack and produces the actual zero EDX used for conversion.high. Between
 * it and finish_scaled_word only MOVs write the second fully initialized pair;
 * ESP stays fixed and compiler C uses no x87 register. finish stores/pops the
 * first result to the real work double, then FILDs the second pair and returns
 * it as ST(0). Subsequent C adds work, subtracts overhead and stores binary64.
 * The physical producer/consumer and both borrowed frame spans are pinned.
 * Neither helper changes ESP; the pair has net+1 x87 result consumed by C.
 *
 * GetTime writes two writable words in native load/store order; aliases remain
 * possible. Cycles/Time preserve their integer zero-extension temporaries and
 * x87 operation/store order. Calibration may be zero or unstable; division and
 * floating exceptions retain the native control-word behavior.
 */
typedef unsigned uint32;
typedef int int32;
typedef double float64;
extern int printf(const char *,...);
extern void PENT_Start(void),PENT_Stop(void),ServiceEvents(void);
#pragma aux ServiceEvents modify exact [];
extern int TIME_AddTimer(int,volatile unsigned *);
extern void TIME_RemoveTimer(int);
extern uint32 PENT_timeh, PENT_timel;
static float64 PENT_megahertz;
static uint32 PENT_timer[2];
static float64 PENT_overhead;

void PENT_GetTime(uint32 *value);
#pragma aux PENT_GetTime modify exact [];
float64 PENT_Cycles(void);
#pragma aux PENT_Cycles value [8087] modify exact [];
float64 PENT_Time(void);
#pragma aux PENT_Time value [8087] modify exact [];
#pragma pack(1)
typedef struct {
 char message[34];
 float64 tenth,ten,millionth,scale_init,scale_cycles,scale_time;
} PentConstants;
#pragma pack()
typedef char PentWidths[sizeof(uint32)==4 && sizeof(int32)==4 && sizeof(float64)==8 && sizeof(PentConstants)==82 ? 1 : -1];
extern const PentConstants pent_constants;
extern uint32 begin_scaled_word(void);
#pragma aux begin_scaled_word = "fild qword ptr [esp+80]" "fmul qword ptr pent_constants+58" "xor edx,edx" value [edx] modify exact [];
extern float64 finish_scaled_word(void);
#pragma aux finish_scaled_word = "fstp qword ptr [esp+88]" "fild qword ptr [esp+80]" value [8087] modify exact [];
extern uint32 eax_word(uint32);
#pragma aux eax_word = parm nomemory [eax] value [eax] modify exact nomemory [];
extern uint32 edx_word(uint32);
#pragma aux edx_word = parm nomemory [edx] value [edx] modify exact nomemory [];
void PENT_Init(void)
{
    struct {
        float64 samples[10];
        struct { volatile uint32 low, high; } conversion;
        float64 work;
    } frame;
    float64 total = 0;
    volatile uint32 ticks = 0;
    uint32 zero, low;
    int32 handle, i;
    PENT_Start();
    PENT_Stop();
    PENT_GetTime(PENT_timer);
    handle = TIME_AddTimer(100, &ticks);
    for (i = 0; i < 10; ++i) {
        ticks = 0;
        PENT_Start();
        while (ticks != 10) ServiceEvents();
        PENT_Stop();
        PENT_GetTime(PENT_timer);
        frame.samples[i] = PENT_Cycles();
    }
    for (i = 0; i < 10; ++i) total += frame.samples[i];
    total = total * pent_constants.tenth * pent_constants.ten;
    PENT_megahertz = total;
    printf(pent_constants.message, PENT_megahertz * pent_constants.millionth);
    TIME_RemoveTimer(handle);
    PENT_Start();
    PENT_Stop();
    PENT_GetTime(PENT_timer);
    frame.conversion.low = PENT_timer[0];
    frame.conversion.high = eax_word(0);
    zero = begin_scaled_word();
    low = eax_word(PENT_timer[1]);
    frame.conversion.high = zero;
    frame.conversion.low = low;
    frame.work = finish_scaled_word() + frame.work - PENT_overhead;
    PENT_overhead = frame.work;
}
#pragma data_seg("CONST","DATA")
const PentConstants pent_constants={"PENT: machine is operating at %f\n",0.1,10.0,0.000001,4294967296.0,4294967296.0,4294967296.0};
#pragma data_seg()
void PENT_GetTime(uint32 *value)
{
    value[0] = PENT_timeh;
    value[1] = PENT_timel;
}
void PENT_StartTimer(void) { PENT_Start(); }
void PENT_StopTimer(void)
{
    PENT_Stop();
    PENT_timer[0] = PENT_timeh;
    PENT_timer[1] = PENT_timel;
}
float64 PENT_Cycles(void){
 float64 result=PENT_timer[0];result*=pent_constants.scale_cycles;result+=PENT_timer[1];result-=PENT_overhead;return result;
}
float64 PENT_Time(void){
 float64 result=PENT_timer[0];result*=pent_constants.scale_time;result+=PENT_timer[1];result-=PENT_overhead;return result/PENT_megahertz;
}
