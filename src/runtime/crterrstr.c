/* Complete historical CRT CODE section, compiled from C. */
extern const char unknown_error[];
extern const char *error_list[];
const char *error_string(int number) { if (number < 0 || number > 15) return unknown_error; return error_list[number]; }
