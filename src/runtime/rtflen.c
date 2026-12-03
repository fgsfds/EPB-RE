/* Complete pinned CRT CODE section; no authored instructions. */
extern long seek_descriptor(int, long, int);
#pragma aux seek_descriptor modify exact [eax ebx edx];
long descriptor_length(int descriptor) {
    long current = seek_descriptor(descriptor, 0L, 1);
    if (current != -1) {
        long end = seek_descriptor(descriptor, 0L, 2);
        seek_descriptor(descriptor, current, 0);
        return end;
    }
    return current;
}
