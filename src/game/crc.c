/* Complete 80-byte CRC section. Right shift of signed int follows the
 * pinned Watcom arithmetic-shift contract. UpdateCRC deliberately sign-
 * extends a table halfword; CalculateCRC uses its unsigned value.
 * A nonempty input must provide count readable bytes. Zero count reads none.
 * Original 512-byte table DATA remains external and unchanged.
 */
extern unsigned short crc16tab[256];
typedef char CRCIntWidthCheck[sizeof(int)==4?1:-1];
typedef char CRCHalfWidthCheck[sizeof(unsigned short)==2?1:-1];
int UpdateCRC(int crc,int byte)
{
    return (crc>>8) ^ (short)crc16tab[(crc^byte)&255];
}
int CalculateCRC(const unsigned char *text,unsigned count)
{
    int crc=0;
    unsigned i=0;
    if(count>0) do {
        unsigned index=(crc^*text)&255;
        crc>>=8;
        crc^=crc16tab[index];
        ++text;
        ++i;
    } while(i<count);
    return crc;
}
