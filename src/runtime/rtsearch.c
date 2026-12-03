/* Complete native substring search. Inputs are readable NUL-terminated byte
 * strings; text is not read for an empty pattern. Overlap/read-only inputs are
 * permitted. All other operations remain compiler-generated C intrinsics.
 *
 * memchr stops at its first match (N1570 7.24.5.1p2), including the initial
 * search for NUL with ~0U. The later scan's count excludes the known text NUL.
 * unsigned flat-address subtraction retains native32-bit distances without
 * overflowing ptrdiff_t. strlen reads only through the pattern terminator.
 * A candidate is before text's NUL; found+1 stays in the same text object.
 *
 * compare_candidate is deliberately NOT C memcmp: its count may exceed the
 * suffix object. Pattern[0..length-1] is nonzero; sequential REPE CMPSB must
 * therefore stop on a short text suffix's NUL, before any byte beyond it.
 * A full match reads exactly length bytes from both strings. The raw boundary
 * supports these two actual spans, without claiming a length-byte text array.
 *
 * Boundary inputs: ESI=text candidate, EDI=pattern, ECX=pattern length>0.
 * PUSH/POP ES is balanced in the current4-byte C frame; DS supplies the flat
 * byte selector and ES is restored, including on the equal branch. EAX is
 * cleared after the native selector-transfer encodings, then becomes0/-1/+1;
 * ECX/ESI/EDI advance, EDX/EBX/EBP and ESP are preserved. The JZ skips exactly
 * the two SBB instructions to POP ES. No C stack access occurs while biased.
 * All17 authored bytes are accounted; no handwritten prologue or scan loop.
 */
typedef char SearchWidths[sizeof(unsigned)==4 && sizeof(void*)==4?1:-1];
extern char *strchr(const char *, int);
#pragma intrinsic(strchr);
extern void *memchr(const void *, int, unsigned);
#pragma intrinsic(memchr);
extern unsigned strlen(const char *);
#pragma intrinsic(strlen);
extern int compare_candidate(const char *, const char *, unsigned);
#pragma aux compare_candidate = "push es" "db 0x8c,0xd8,0x8e,0xc0" \
    "xor eax,eax" "repe cmpsb" "db 0x74,0x05" "sbb eax,eax" \
    "sbb eax,-1" "pop es" parm [esi] [edi] [ecx] value [eax] \
    modify exact [eax ecx esi edi];
char *strstr(const char *text, const char *pattern) {
    const char *end;
    unsigned length;
    if (!*pattern) return (char *)text;
    if (!pattern[1]) return strchr(text, *pattern);
    end = memchr(text, 0, ~0U);
    length = strlen(pattern);
    while (((unsigned)end - (unsigned)text) >= length) {
        const char *found = memchr(text, *pattern, ((unsigned)end - (unsigned)text));
        if (!found) break;
        if (!compare_candidate(found, pattern, length)) return (char *)found;
        text = found + 1;
    }
    return 0;
}
