/* Complete historical CRT CODE section, compiled from C. */
extern long seek_descriptor(int, long, int);
#pragma aux seek_descriptor modify exact [eax ebx edx];
long descriptor_position(int descriptor) { return seek_descriptor(descriptor, 0L, 1); }
