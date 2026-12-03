/* SPDX-License-Identifier: GPL-2.0-or-later */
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

/* EPB adaptation of abedegno/duke3d-1.3d revision
 * 69037cb710a2017f55da983754fc72e225789cc0, src/mact/keyboard.c.
 * Modern reconstruction, not historical source identity; GPL: ../audio/COPYING.
 * All native CONST594, relocated DATA696 and zero BSS397 remain in their
 * original owner. The C unit defines no storage or enlarged scan-name table.
 *
 * KeyEvent's keyboard protocol uses scans0..127. The actual vidmsdos ISR masks
 * normal inputs with7Fh; its128-byte extended map contains0..108, and Pause
 * emits59h. It filters zero/prefix events before the call. This is the only
 * named native KeyEvent caller. Character-map and key-state extents are128.
 * Queue head/tail start zero and every update masks to255; IRQ publication
 * and polling remain volatile. A nearly full queue may retain only an extended
 * key's zero prefix; do not make the two-byte insertion atomic or repair drops.
 *
 * ScanStrings has exactly109 pointers, but the native guard/search accepts
 * index109. The7-byte raw scan load and12-byte load/comparison-call boundary
 * preserve that access and arbitrary resulting flat address, including zero.
 * The comparison target remains its original native module: its former C
 * baseline requires valid strings and is not qualified for this path. Raw
 * reads/calls retain low-memory behavior and faults without C table overruns
 * or invalid-pointer dereferences. User strings follow the normal NUL-string
 * contract; returned scan-name pointers are not dereferenced by this unit.
 * scan_index consumes the actual promoted byte in EAX before string setup;
 * it has no authored instructions and no fabricated register clobbers.
 *
 * Getch waits through native ServiceEvents (RET) until IRQ queue publication.
 * Startup/shutdown keep original calls, flag writes, clear order and returns;
 * the128-byte key-state clear still calls the native memset implementation.
 */
typedef unsigned char byte,kb_scancode;
typedef long boolean;
typedef char KeyboardWidths[sizeof(unsigned)==4 && sizeof(boolean)==4 && sizeof(void*)==4 && sizeof(kb_scancode)==1 ? 1 : -1];
#define true 1
#define false 0
#define MAXKEYBOARDSCAN 128
#define sc_None 0
#define sc_LastScanCode 110
#define sc_RightShift 0x36
#define sc_LeftShift 0x2a
#define sc_Kpad_Star 0x37
extern int printf(const char *,...);
extern void *memset(void *,int,unsigned);
extern volatile kb_scancode KB_LastScan;
void KB_Addch(char);
boolean KB_KeypadActive(void);




extern char KeyboardQueue[256];
extern volatile byte KB_KeyDown[MAXKEYBOARDSCAN];
extern volatile unsigned Keytail;
extern volatile boolean KeyPadActive;
extern volatile unsigned Keyhead;

extern boolean KeyboardStarted;
extern char ASCIINames[128],ShiftNames[128];
extern char *ScanStrings[109];
extern char KB_start_message[30];
extern unsigned scan_index(unsigned);
#pragma aux scan_index = parm nomemory [eax] value [eax] modify exact nomemory [];
extern char *native_scan(unsigned);
#pragma aux native_scan = "mov eax,dword ptr ScanStrings[eax*4]" parm [eax] value [eax] modify exact nomemory [eax];
extern int foreign_compare(unsigned,const char *);
extern int native_compare(unsigned,const char *);
#pragma aux native_compare = "mov eax,dword ptr ScanStrings[eax*4]" "call foreign_compare" parm [eax] [edx] value [eax] modify exact [eax edx];
/* Inferred no-argument register-ABI hooks observed in the native module. */
extern void ServiceEvents(void);
extern void KEYBOARD_Startup(void);
extern void KEYBOARD_Shutdown(void);

void KB_KeyEvent(int scancode, boolean keypressed)
{
    char ch;
    if (!keypressed) {
        KB_KeyDown[scancode] = false;
        return;
    }
    KB_KeyDown[scancode] = true;
    KB_LastScan = scancode;
    if (!KB_KeypadActive() && ((scancode >= 0x47 && scancode <= 0x53) ||
                         (scancode >= 0x67 && scancode <= 0x68) ||
                         scancode == sc_Kpad_Star))
        ch = 0;
    else if (KB_KeyDown[sc_RightShift] || KB_KeyDown[sc_LeftShift])
        ch = ShiftNames[scancode];
    else
        ch = ASCIINames[scancode];
    KB_Addch(ch);
    if (!ch) KB_Addch(scancode);
}

boolean KB_KeyWaiting(void) { return Keyhead != Keytail; }

char KB_Getch(void)
{
    char ch;
    while (!KB_KeyWaiting()) ServiceEvents();
    ch = KeyboardQueue[Keyhead];
    Keyhead = (Keyhead + 1) & 255;
    return ch;
}

void KB_Addch(char ch)
{
    unsigned next = (Keytail + 1) & 255;
    if (next != Keyhead) {
        KeyboardQueue[Keytail] = ch;
        Keytail = next;
    }
}

void KB_TurnKeypadOn(void) { KeyPadActive = true; }
void KB_TurnKeypadOff(void) { KeyPadActive = false; }
boolean KB_KeypadActive(void) { return KeyPadActive; }
void KB_FlushKeyboardQueue(void) { Keyhead = 0; Keytail = 0; }
void KB_ClearKeysDown(void)
{
    KB_LastScan = sc_None;
    memset((void *)KB_KeyDown, 0, MAXKEYBOARDSCAN);
}
char *KB_ScanCodeToString(kb_scancode scancode)
{
    if (scancode >= sc_LastScanCode) scancode = sc_None;
    return native_scan(scancode);
}
kb_scancode KB_StringToScanCode(char *string)
{
    kb_scancode scan;
    for (scan = 0; scan < sc_LastScanCode; scan++) {
        unsigned index=scan_index(scan);
        if (!native_compare(index,string)) return scan;
    }
    return sc_None;
}
void KB_Startup(void)
{
    if (KeyboardStarted) return;
    KeyboardStarted = true;
    KB_TurnKeypadOff();
    KB_FlushKeyboardQueue();
    KB_ClearKeysDown();
    KEYBOARD_Startup();
    printf(KB_start_message);
}
void KB_Shutdown(void)
{
    if (!KeyboardStarted) return;
    KeyboardStarted = false;
    KEYBOARD_Shutdown();
    KB_FlushKeyboardQueue();
    KB_ClearKeysDown();
}
extern volatile kb_scancode KB_LastScan;
