/* Sprite tile triggers; retail additionally calls its handler for two tiles. The tile field is
 * at byte offset 14 in the original sprite record. Alignment remains separate. */
#ifndef GAME_UPDATE
#define GAME_UPDATE 1
#endif

#if !GAME_UPDATE
extern const char trigger_message[];
extern void trigger_handler(const char *);
#pragma aux trigger_handler modify exact [eax];
#endif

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
#if GAME_UPDATE
        return 1;
#else
        break;
    case 3744:
    case 3747:
        trigger_handler(trigger_message);
        break;
#endif
    default:
        return 0;
    }
#if !GAME_UPDATE
    return 1;
#endif
}
