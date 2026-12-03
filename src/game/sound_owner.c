/* Sound ownership records differ between the two original DOS releases. */
#ifndef STRIDE
#define STRIDE 44
#endif
#ifndef SLOT_FAMILY
#define SLOT_FAMILY 0
#endif
#if SLOT_FAMILY == 0
#define SLOT_ARRAY sound_slots_a
#define SLOT_COUNT sound_count_a
#define LOOKUP find_sound_owner_a
#else
#define SLOT_ARRAY sound_slots_b
#define SLOT_COUNT sound_count_b
#define LOOKUP find_sound_owner_b
#endif

typedef struct {
    int owner;
    unsigned char other[STRIDE - 4];
} SoundSlot;
typedef char SlotWidthCheck[sizeof(SoundSlot) == STRIDE ? 1 : -1];

extern SoundSlot SLOT_ARRAY[];
extern int SLOT_COUNT;

int LOOKUP(int owner)
{
    int index;
    for (index = 0; index < SLOT_COUNT; ++index)
        if (SLOT_ARRAY[index].owner == owner)
            return index;
    return -1;
}
