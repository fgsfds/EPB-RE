/* Frame-rate display for the pinned 32-bit engine ABI.
 * Register-only helpers emit no handwritten instructions. The sample in EDX
 * remains initialized and unchanged through its comparison and subtraction.
 * Color parameter slots contain promoted 32-bit words; this call selects
 * fully sign-extended 31 and -21 before passing them to printext256. */
extern void select_shade(short);
#pragma aux select_shade = parm [ecx] modify exact [];
extern int current_shade(void);
#pragma aux current_shade = value [ecx] modify exact [];
extern const char *prepare_text(short, const char *);
#pragma aux prepare_text = parm [ebx] [eax] value [eax] modify exact [];
extern int current_color(void);
#pragma aux current_color = value [ebx] modify exact [];
extern void select_sample(int);
#pragma aux select_sample = parm [edx] modify exact [];
extern int current_sample(void);
#pragma aux current_sample = value [edx] modify exact [];
extern int in_eax(int);
#pragma aux in_eax = parm [eax] value [eax] modify exact [];
extern int in_ebx(int);
#pragma aux in_ebx = parm [ebx] value [ebx] modify exact [];
extern int totalclock, clock_samples[16], window_x1, window_y1;
extern unsigned sample_index;
extern const char fps_format[];
extern int format_text(char *, const char *, ...);
#pragma aux format_text parm caller [] modify exact [eax];
extern void draw_text(int, int, int, int, const char *, char);
#pragma aux draw_text parm [eax] [edx] [ebx] [ecx] modify exact [eax ebx edx];
void display_frame_rate(void)
{
    int now = totalclock;
    unsigned byte_offset = (unsigned)in_eax((int)(sample_index * 4U));
    char text[12];
    select_sample(*(int *)((unsigned char *)&clock_samples + byte_offset));
    if (now != current_sample()) {
        int elapsed = in_ebx(now);
        int numerator = in_eax(1920);
        elapsed = in_ebx((int)((unsigned)elapsed - (unsigned)current_sample()));
        format_text(text, fps_format, numerator / elapsed);
        select_shade(-21);
        draw_text(window_x1, window_y1, current_color(), current_shade(), prepare_text(31, text), 1);
        clock_samples[sample_index] = now;
    }
    sample_index = (sample_index + 1U) & 15U;
}
