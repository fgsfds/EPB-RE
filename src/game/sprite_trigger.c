/* The update release accepts these sprite tile triggers. The tile field is
 * at byte offset 14 in the original sprite record. Alignment remains separate. */
typedef struct {
    unsigned char before_tile[14];
    unsigned short tile;
} Sprite;

int sprite_trigger(Sprite *sprite)
{
    switch (sprite->tile) {
    case 53:
    case 55:
    case 56:
    case 57:
    case 59:
    case 61:
    case 1348:
        return 1;
    default:
        return 0;
    }
}
