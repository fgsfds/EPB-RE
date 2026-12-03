/* Exact clock thunk and NULL-stream flush dispatcher. */
extern unsigned read_clock_ticks(void);
#pragma aux read_clock_ticks modify exact [eax];
unsigned clock_ticks(void) { return read_clock_ticks(); }

typedef struct Stream Stream;
extern int flush_stream(Stream *);
#pragma aux flush_stream modify exact [eax];
extern void flush_all_streams(void);
#pragma aux flush_all_streams modify exact [eax];
int flush_optional_stream(Stream *stream)
{
    if (stream != 0) return flush_stream(stream);
    flush_all_streams();
    return 0;
}
