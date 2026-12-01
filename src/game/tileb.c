/* Map-tile family classifier; the original sprite picture is at byte 14. */
typedef struct {
    unsigned char before_tile[14];
    unsigned short tile;
} Sprite;

int map_tile_family_b(Sprite *sprite)
{
    switch (sprite->tile) {
    case 0x214:
    case 0x23c:
    case 0x33c:
    case 0x93c:
    case 0xa3c:
    case 0xb3c:
    case 0xc3c:
    case 0xd3c:
        return 1;
    default:
        return 0;
    }
}
