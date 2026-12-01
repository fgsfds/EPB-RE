/* Exact EPB CRT restoration, adapted from the matching Fate-RE idioms. */
typedef struct { char *next; char fields[12]; unsigned count; } FormatSink;
typedef void (*PutCharacter)(FormatSink *, unsigned);
void put_character(FormatSink *sink, unsigned ch) { *sink->next++=(char)ch; ++sink->count; }
extern int format_engine(char *, const char *, char **, PutCharacter);
#pragma aux format_engine modify exact [eax edx ebx ecx];
int format_buffer(char *destination, const char *format, char **arguments) {
 char *saved=destination;
 int count=format_engine(destination,format,arguments,put_character);
 saved[count]=0;
 return count;
}
extern void target_first(void),target_second(void);
void first_thunk(void) {target_first();}
void second_thunk(void) {target_second();}
