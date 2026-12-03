/* Complete CRT floating scanner callback, including the x87 return ABI.
 * The input meets the existing decimal parser's readable-string contract;
 * result points to a writable, naturally aligned double. The parser remains
 * a separate original section. The compiler generates every instruction.
 */
extern double parse_double(const char *, char **);
#pragma aux parse_double parm [eax] [edx] value [8087] modify exact [eax edx];

void scan_converter(const char *text, double *result)
{
    *result = parse_double(text, 0);
}
