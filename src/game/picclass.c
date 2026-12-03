/* Original tile whitelist plus the runtime actor-flag fallback. */
extern unsigned char actor_flags[];
int picture_actor(short picture)
{
    switch ((unsigned short)picture) {
    case 0x23a:
    case 0x23c:
    case 0x2a3:
    case 0x33a:
    case 0x33c:
    case 0x4f3:
    case 0x60e:
    case 0x690:
    case 0x691:
    case 0x692:
    case 0x6b3:
    case 0x6bd:
    case 0x6cd:
    case 0x6ce:
    case 0x6d0:
    case 0x71c:
    case 0x758:
    case 0x780:
    case 0x781:
    case 0x7a8:
    case 0x7d0:
    case 0x7d1:
    case 0x7fd:
    case 0x848:
    case 0x866:
    case 0x870:
    case 0x875:
    case 0x938:
    case 0x942:
    case 0x943:
    case 0x944:
    case 0x945:
    case 0x946:
    case 0x947:
    case 0x948:
    case 0x949:
    case 0x974:
    case 0xa46:
    case 0xa96:
    case 0xac8:
    case 0x1284:
        return 1;
    default:
        if (actor_flags[picture]) return 1;
    }
    return 0;
}
