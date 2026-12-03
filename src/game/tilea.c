/* Map-tile family classifier; the original sprite picture is at byte 14. */
typedef struct {
    unsigned char before_tile[14];
    unsigned short tile;
} Sprite;

int map_tile_family_a(Sprite *sprite)
{
    switch (sprite->tile) {
    case 0x23a:
    case 0x33a:
    case 0x93a:
    case 0xa3a:
    case 0xb3a:
    case 0xc3a:
    case 0xd3a:
        return 1;
    default:
        return 0;
    }
}
