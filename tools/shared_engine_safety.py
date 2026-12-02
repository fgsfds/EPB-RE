"""Reviewed, individually qualified safety changes to the pinned engine source.

These are research inputs, not registered production replacements. Callers must
verify the original source Git blobs first and requalify the complete object.
"""
GETANGLE_NEGATION = {
    'id': 'getangle-unsigned-negation',
    'file': 'engine.c',
    'before': 'if (xvect == -yvect)',
    'after': 'if ((unsigned long)xvect == 0UL-(unsigned long)yvect)',
    'contract': (
        'Pinned DOS compiler has 32-bit long and unsigned long. Conversion of '
        'either signed input to unsigned is defined modulo 2^32. Unsigned '
        'subtraction computes the native NEG low word even for LONG_MIN. '
        'Equality consumes the unsigned representations with no signed cast. '
        'Other source arithmetic and all ABI declarations remain unreviewed.'),
}
INSIDE_DETERMINANT = {
    'id': 'inside-unsigned-determinant',
    'file': 'engine.c',
    'before': 'cnt ^= (x1*y2-x2*y1)^y2;',
    'after': ('cnt ^= ((unsigned long)x1*(unsigned long)y2-'
              '(unsigned long)x2*(unsigned long)y1)^(unsigned long)y2;'),
    'contract': (
        'All four signed coordinate differences have already been evaluated. '
        'Convert each operand to unsigned before either product. Products and '
        'their subtraction wrap modulo 2^32; XOR uses the unsigned y2 word and '
        'the result is consumed directly by unsigned cnt. This removes signed '
        'product/subtraction overflow with no conversion back to signed. The '
        'earlier coordinate subtractions, wall indexes and loop bounds remain '
        'unreviewed; this is not a whole-function safety claim.'),
}
REWRITES = (GETANGLE_NEGATION, INSIDE_DETERMINANT)


def apply(data):
    """Require each reviewed original site exactly once; never guess a match."""
    applied = []
    for row in REWRITES:
        old, new = row['before'].encode('ascii'), row['after'].encode('ascii')
        if data.count(old) != 1:
            raise ValueError('Expected exactly one original site: ' + row['id'])
        data = data.replace(old, new)
        applied.append(dict(row))
    return data, applied
