/* Complete historical standard-stream selector; record width is 26 bytes. */
typedef struct Stream { unsigned char data[26]; } Stream;
extern Stream standard_streams[6];
extern unsigned eax_word(unsigned);
#pragma aux eax_word = parm [eax] value [eax] modify exact [];
extern unsigned edx_word(unsigned);
#pragma aux edx_word = parm [edx] value [edx] modify exact [];
Stream *standard_stream(unsigned index)
{
    if (index > 5) return 0;
    {
        unsigned original = edx_word(index);
        unsigned offset = eax_word(index << 2);
        offset = eax_word(offset - original);
        offset = eax_word(offset << 2);
        offset = eax_word(offset + original);
        offset += offset;
        return (Stream *)((unsigned char *)&standard_streams + offset);
    }
}
