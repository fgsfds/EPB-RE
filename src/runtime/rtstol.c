/* Complete pinned CRT strtol/strtoul CODE section; no authored instructions. */
extern const unsigned char ctype_flags[257];
/* Native table entry zero is radix 2, not radix zero. */
extern const unsigned thresholds[35];
extern void store_errno(int);
#pragma aux store_errno modify exact [eax];
extern int ascii_lower(int);
#pragma aux ascii_lower modify exact [eax];
extern unsigned eax_word(unsigned);
#pragma aux eax_word = parm [eax] value [eax] modify exact [];
extern unsigned ebx_word(unsigned);
#pragma aux ebx_word = parm [ebx] value [ebx] modify exact [];
extern unsigned edx_word(unsigned);
#pragma aux edx_word = parm [edx] value [edx] modify exact [];
extern unsigned edi_word(unsigned);
#pragma aux edi_word = parm [edi] value [edi] modify exact [];
/* Register states are initialized in the complete compiled context:
 * EAX by the input pointer/byte or a masked classification value;
 * EDX by the digit-helper input; EDI by a validated radix;
 * CH by the sign byte and CL by zero before digit accumulation. */
extern unsigned current_word(void);
#pragma aux current_word = value [eax] modify exact [];
extern unsigned current_code(void);
#pragma aux current_code = value [edx] modify exact [];
extern unsigned current_offset(void);
#pragma aux current_offset = value [edi] modify exact [];
extern unsigned char al_byte(unsigned char);
#pragma aux al_byte = parm [al] value [al] modify exact [];
extern unsigned char ch_byte(unsigned char);
#pragma aux ch_byte = parm [ch] value [ch] modify exact [];
extern unsigned char cl_byte(unsigned char);
#pragma aux cl_byte = parm [cl] value [cl] modify exact [];
extern unsigned char current_sign(void);
#pragma aux current_sign = value [ch] modify exact [];
extern unsigned char current_overflow(void);
#pragma aux current_overflow = value [cl] modify exact [];
static int digit_value(unsigned);
#pragma aux digit_value modify exact [eax];
typedef union EndPhase { char **output; int signed_result; } EndPhase;
typedef union Classification { unsigned word; unsigned char bytes[4]; } Classification;
typedef struct ParseState { int signed_mode; const char *begin; int digit; } ParseState;
typedef char EndPhaseWidthCheck[sizeof(EndPhase) == 4 ? 1 : -1];
typedef char ClassificationWidthCheck[sizeof(Classification) == 4 ? 1 : -1];
typedef char ParseStateWidthCheck[sizeof(ParseState) == 12 ? 1 : -1];
/* The four-byte union travels in the original EDX parameter word. Its
 * pointer member is finished before its signed-result member is written. */
static unsigned parse_root(const char *, EndPhase, int, int);
#pragma aux parse_root parm [eax] [edx] [ebx] [ecx];
static unsigned parse_root(const char *text, EndPhase phase, int radix, int signed_mode) {
    const char *cursor;
    Classification classification;
    volatile ParseState state;
    unsigned value;
    state.signed_mode = signed_mode;
    if (phase.output) *phase.output = (char *)text;
    cursor = text;
    for (;;) {
        unsigned index;
        al_byte((unsigned char)*cursor);
        al_byte((unsigned char)(current_word() + 1U));
        index = eax_word(current_word() & 255U);
        al_byte(ctype_flags[index]);
        al_byte((unsigned char)(current_word() & 2U));
        classification.word = current_word() & 255U;
        if (!classification.word) break;
        ++cursor;
    }
    ch_byte((unsigned char)*cursor);
    /* The completed whitespace test leaves an initialized zero word. */
    classification.bytes[0] = current_sign();
    eax_word(classification.word);
    if (current_word() == '+' || current_word() == '-') ++cursor;
    if (radix == 0) {
        if (eax_word((unsigned char)*cursor) == '0' &&
            (eax_word((unsigned char)cursor[1]) == 'x' || current_word() == 'X')) radix = 16;
        else if (eax_word((unsigned char)*cursor) == '0') radix = 8;
        else radix = 10;
    }
    if (radix < 2 || radix > 36) {
        store_errno(13);
        value = 0;
        goto done;
    }
    if (radix == 16 && eax_word((unsigned char)*cursor) == '0' &&
        (eax_word((unsigned char)cursor[1]) == 'x' || current_word() == 'X')) cursor += 2;
    state.begin = cursor;
    edi_word((unsigned)radix);
    cl_byte(0);
    value = ebx_word(0);
    edi_word(current_offset() << 2);
    for (;;) {
        int digit = digit_value((unsigned char)*cursor);
        state.digit = digit;
        if (digit >= radix) break;
        /* Radix is 2..36: this aligned offset is 0..136 within 140 bytes. */
        if (value > *(const unsigned *)((const unsigned char *)thresholds + (current_offset() - 8U))) cl_byte(1);
        { unsigned previous = eax_word(value);
          value *= (unsigned)radix;
          value += (unsigned)state.digit;
          if (value < previous) cl_byte(1); }
        ++cursor;
    }
    if (cursor == state.begin) cursor = text;
    if (phase.output) *phase.output = (char *)cursor;
    if (state.signed_mode == 1 && value >= 0x80000000U &&
        (value != 0x80000000U || eax_word(current_sign()) != '-')) cl_byte(1);
    if (current_overflow()) {
        int error = (int)eax_word(14);
        /* No end-pointer access follows this change of union member. */
        phase.signed_result = state.signed_mode;
        store_errno(error);
        if (!phase.signed_result) value = 0xffffffffU;
        else if (eax_word(current_sign()) == '-') value = 0x80000000U;
        else value = 0x7fffffffU;
    } else if (eax_word(current_sign()) == '-') value = 0U - value;
done:
    return value;
}
unsigned parse_unsigned(const char *text, char **end, int radix) {
    EndPhase phase;
    phase.output = end;
    return parse_root(text,phase,radix,0);
}
int parse_signed(const char *text, char **end, int radix) {
    EndPhase phase;
    phase.output = end;
    return (int)parse_root(text,phase,radix,1);
}
static int digit_value(unsigned input) {
    edx_word((unsigned char)input);
    if ((int)current_code() >= '0' && (int)current_code() <= '9')
        return (int)(current_code() - '0');
    ascii_lower((int)eax_word(current_word() & 255U));
    edx_word(current_word());
    edx_word(current_code() & 255U);
    if ((int)current_code() >= 'a' && (int)current_code() <= 'i')
        return (int)(current_code() - ('a' - 10));
    edx_word((unsigned char)current_word());
    if ((int)current_code() >= 'j' && (int)current_code() <= 'r')
        return (int)(current_code() - ('j' - 19));
    eax_word(current_word() & 255U);
    if ((int)current_word() >= 's' && (int)current_word() <= 'z')
        return (int)(current_word() - ('s' - 28));
    return 37;
}
