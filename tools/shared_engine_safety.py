"""Reviewed, individually qualified safety changes to the pinned engine source.

// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release.

These are research inputs, not registered production replacements. Callers must
verify the original source Git blobs first and requalify the complete object.
"""
import re

GETANGLE_NEGATION = {
    'id': 'getangle-unsigned-negation',
    'function': 'getangle',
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
    'function': 'inside',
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
        'coordinate subtractions are normalized separately. Wall indexes and loop '
        'bounds remain unreviewed; this is not a whole-function safety claim.'),
}
GEOMETRY_REWRITES = [
    {
        "id": "inside-coordinate-1",
        "file": "engine.c",
        "function": "inside",
        "before": "wal->y-y",
        "after": "(long)((unsigned long)wal->y-(unsigned long)y)",
        "contract": "Subtract modulo 2^32 in unsigned long, then use the pinned DOS signed32 representation. No signed subtraction overflows. Geometry array/loop bounds remain a separate precondition."
    },
    {
        "id": "inside-coordinate-2",
        "file": "engine.c",
        "function": "inside",
        "before": "wall[wal->point2].y-y",
        "after": "(long)((unsigned long)wall[wal->point2].y-(unsigned long)y)",
        "contract": "Subtract modulo 2^32 in unsigned long, then use the pinned DOS signed32 representation. No signed subtraction overflows. Geometry array/loop bounds remain a separate precondition."
    },
    {
        "id": "inside-coordinate-3",
        "file": "engine.c",
        "function": "inside",
        "before": "wal->x-x",
        "after": "(long)((unsigned long)wal->x-(unsigned long)x)",
        "contract": "Subtract modulo 2^32 in unsigned long, then use the pinned DOS signed32 representation. No signed subtraction overflows. Geometry array/loop bounds remain a separate precondition."
    },
    {
        "id": "inside-coordinate-4",
        "file": "engine.c",
        "function": "inside",
        "before": "wall[wal->point2].x-x",
        "after": "(long)((unsigned long)wall[wal->point2].x-(unsigned long)x)",
        "contract": "Subtract modulo 2^32 in unsigned long, then use the pinned DOS signed32 representation. No signed subtraction overflows. Geometry array/loop bounds remain a separate precondition."
    },
    {
        "id": "getceilzofslope-line-8",
        "file": "engine.c",
        "function": "getceilzofslope",
        "before": "\tdx = wall[wal->point2].x-wal->x; dy = wall[wal->point2].y-wal->y;\n",
        "after": "\tdx = (long)((unsigned long)wall[wal->point2].x-(unsigned long)wal->x); dy = (long)((unsigned long)wall[wal->point2].y-(unsigned long)wal->y);\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "getceilzofslope-line-9",
        "file": "engine.c",
        "function": "getceilzofslope",
        "before": "\ti = (nsqrtasm(dx*dx+dy*dy)<<5); if (i == 0) return(sector[sectnum].ceilingz);\n",
        "after": "\ti = (long)((unsigned long)nsqrtasm((long)((unsigned long)dx*(unsigned long)dx+(unsigned long)dy*(unsigned long)dy))<<5); if (i == 0) return(sector[sectnum].ceilingz);\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "getceilzofslope-line-10",
        "file": "engine.c",
        "function": "getceilzofslope",
        "before": "\tj = dmulscale3(dx,day-wal->y,-dy,dax-wal->x);\n",
        "after": "\tj = dmulscale3(dx,(long)((unsigned long)day-(unsigned long)wal->y),(long)(0UL-(unsigned long)dy),(long)((unsigned long)dax-(unsigned long)wal->x));\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "getceilzofslope-line-11",
        "file": "engine.c",
        "function": "getceilzofslope",
        "before": "\treturn(sector[sectnum].ceilingz+scale(sector[sectnum].ceilingheinum,j,i));\n",
        "after": "\treturn((long)((unsigned long)sector[sectnum].ceilingz+(unsigned long)scale(sector[sectnum].ceilingheinum,j,i)));\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "getflorzofslope-line-8",
        "file": "engine.c",
        "function": "getflorzofslope",
        "before": "\tdx = wall[wal->point2].x-wal->x; dy = wall[wal->point2].y-wal->y;\n",
        "after": "\tdx = (long)((unsigned long)wall[wal->point2].x-(unsigned long)wal->x); dy = (long)((unsigned long)wall[wal->point2].y-(unsigned long)wal->y);\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "getflorzofslope-line-9",
        "file": "engine.c",
        "function": "getflorzofslope",
        "before": "\ti = (nsqrtasm(dx*dx+dy*dy)<<5); if (i == 0) return(sector[sectnum].floorz);\n",
        "after": "\ti = (long)((unsigned long)nsqrtasm((long)((unsigned long)dx*(unsigned long)dx+(unsigned long)dy*(unsigned long)dy))<<5); if (i == 0) return(sector[sectnum].floorz);\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "getflorzofslope-line-10",
        "file": "engine.c",
        "function": "getflorzofslope",
        "before": "\tj = dmulscale3(dx,day-wal->y,-dy,dax-wal->x);\n",
        "after": "\tj = dmulscale3(dx,(long)((unsigned long)day-(unsigned long)wal->y),(long)(0UL-(unsigned long)dy),(long)((unsigned long)dax-(unsigned long)wal->x));\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "getflorzofslope-line-11",
        "file": "engine.c",
        "function": "getflorzofslope",
        "before": "\treturn(sector[sectnum].floorz+scale(sector[sectnum].floorheinum,j,i));\n",
        "after": "\treturn((long)((unsigned long)sector[sectnum].floorz+(unsigned long)scale(sector[sectnum].floorheinum,j,i)));\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "getzsofslope-line-12",
        "file": "engine.c",
        "function": "getzsofslope",
        "before": "\t\tdx = wal2->x-wal->x; dy = wal2->y-wal->y;\n",
        "after": "\t\tdx = (long)((unsigned long)wal2->x-(unsigned long)wal->x); dy = (long)((unsigned long)wal2->y-(unsigned long)wal->y);\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "getzsofslope-line-13",
        "file": "engine.c",
        "function": "getzsofslope",
        "before": "\t\ti = (nsqrtasm(dx*dx+dy*dy)<<5); if (i == 0) return;\n",
        "after": "\t\ti = (long)((unsigned long)nsqrtasm((long)((unsigned long)dx*(unsigned long)dx+(unsigned long)dy*(unsigned long)dy))<<5); if (i == 0) return;\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "getzsofslope-line-14",
        "file": "engine.c",
        "function": "getzsofslope",
        "before": "\t\tj = dmulscale3(dx,day-wal->y,-dy,dax-wal->x);\n",
        "after": "\t\tj = dmulscale3(dx,(long)((unsigned long)day-(unsigned long)wal->y),(long)(0UL-(unsigned long)dy),(long)((unsigned long)dax-(unsigned long)wal->x));\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "getzsofslope-line-15",
        "file": "engine.c",
        "function": "getzsofslope",
        "before": "\t\tif (sec->ceilingstat&2) *ceilz = (*ceilz)+scale(sec->ceilingheinum,j,i);\n",
        "after": "\t\tif (sec->ceilingstat&2) *ceilz = (long)((unsigned long)(*ceilz)+(unsigned long)scale(sec->ceilingheinum,j,i));\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "getzsofslope-line-16",
        "file": "engine.c",
        "function": "getzsofslope",
        "before": "\t\tif (sec->floorstat&2) *florz = (*florz)+scale(sec->floorheinum,j,i);\n",
        "after": "\t\tif (sec->floorstat&2) *florz = (long)((unsigned long)(*florz)+(unsigned long)scale(sec->floorheinum,j,i));\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "alignceilslope-line-7",
        "file": "engine.c",
        "function": "alignceilslope",
        "before": "\tdax = wall[wal->point2].x-wal->x;\n",
        "after": "\tdax = (long)((unsigned long)wall[wal->point2].x-(unsigned long)wal->x);\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "alignceilslope-line-8",
        "file": "engine.c",
        "function": "alignceilslope",
        "before": "\tday = wall[wal->point2].y-wal->y;\n",
        "after": "\tday = (long)((unsigned long)wall[wal->point2].y-(unsigned long)wal->y);\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "alignceilslope-line-10",
        "file": "engine.c",
        "function": "alignceilslope",
        "before": "\ti = (y-wal->y)*dax - (x-wal->x)*day; if (i == 0) return;\n",
        "after": "\ti = (long)(((unsigned long)y-(unsigned long)wal->y)*(unsigned long)dax-((unsigned long)x-(unsigned long)wal->x)*(unsigned long)day); if (i == 0) return;\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "alignceilslope-line-11",
        "file": "engine.c",
        "function": "alignceilslope",
        "before": "\tsector[dasect].ceilingheinum = scale((z-sector[dasect].ceilingz)<<8,\n",
        "after": "\tsector[dasect].ceilingheinum = scale((long)(((unsigned long)z-(unsigned long)sector[dasect].ceilingz)<<8),\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "alignceilslope-line-12",
        "file": "engine.c",
        "function": "alignceilslope",
        "before": "\t\t\t\t\t\t\t\t\t\t\t\t\t nsqrtasm(dax*dax+day*day),i);\n",
        "after": "\t\t\t\t\t\t\t\t\t\t\t\t\t nsqrtasm((long)((unsigned long)dax*(unsigned long)dax+(unsigned long)day*(unsigned long)day)),i);\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "alignflorslope-line-7",
        "file": "engine.c",
        "function": "alignflorslope",
        "before": "\tdax = wall[wal->point2].x-wal->x;\n",
        "after": "\tdax = (long)((unsigned long)wall[wal->point2].x-(unsigned long)wal->x);\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "alignflorslope-line-8",
        "file": "engine.c",
        "function": "alignflorslope",
        "before": "\tday = wall[wal->point2].y-wal->y;\n",
        "after": "\tday = (long)((unsigned long)wall[wal->point2].y-(unsigned long)wal->y);\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "alignflorslope-line-10",
        "file": "engine.c",
        "function": "alignflorslope",
        "before": "\ti = (y-wal->y)*dax - (x-wal->x)*day; if (i == 0) return;\n",
        "after": "\ti = (long)(((unsigned long)y-(unsigned long)wal->y)*(unsigned long)dax-((unsigned long)x-(unsigned long)wal->x)*(unsigned long)day); if (i == 0) return;\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "alignflorslope-line-11",
        "file": "engine.c",
        "function": "alignflorslope",
        "before": "\tsector[dasect].floorheinum = scale((z-sector[dasect].floorz)<<8,\n",
        "after": "\tsector[dasect].floorheinum = scale((long)(((unsigned long)z-(unsigned long)sector[dasect].floorz)<<8),\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    },
    {
        "id": "alignflorslope-line-12",
        "file": "engine.c",
        "function": "alignflorslope",
        "before": "\t\t\t\t\t\t\t\t\t\t\t\t  nsqrtasm(dax*dax+day*day),i);\n",
        "after": "\t\t\t\t\t\t\t\t\t\t\t\t  nsqrtasm((long)((unsigned long)dax*(unsigned long)dax+(unsigned long)day*(unsigned long)day)),i);\n",
        "contract": "Unsigned 32-bit products, sums, differences, negation and fixed-count shifts retain native low-word arithmetic. Explicit signed casts use the separately verified pinned DOS compiler model. Existing helper ABI/division and geometry/output-pointer bounds are not qualified by this expression rewrite."
    }
]
REWRITES = (GETANGLE_NEGATION, INSIDE_DETERMINANT) + tuple(GEOMETRY_REWRITES)

WORD_MODEL_SOURCE = b"""/* Research-only pinned DOS representation check; never inserted in ENGINE.C. */
typedef char WordModelCheck[(sizeof(long)==4 && sizeof(unsigned long)==4 && sizeof(int)==4 && sizeof(short)==2 && ~0L==-1L && (long)0xffffffffUL==-1L && (long)0x80000000UL==(-2147483647L-1L))?1:-1];
long epb_word_model(unsigned long word) { return (long)word; }
"""


def apply(data):
    """Require each reviewed site exactly once in its pinned function scope."""
    applied = []
    for row in REWRITES:
        name = row['function'].encode('ascii')
        pattern = rb'(?m)^' + re.escape(name) + rb'[ \t]*\([^\n]*\)\n\{'
        definitions = list(re.finditer(pattern, data))
        if len(definitions) != 1:
            raise ValueError('Expected exactly one original function: ' + row['function'])
        start = definitions[0].start()
        # Pinned upstream functions have their outer closing brace at column 0.
        end = data.find(b'\n}\n', definitions[0].end())
        if end < 0:
            raise ValueError('Missing original function end: ' + row['function'])
        end += 3
        body = data[start:end]
        old, new = row['before'].encode('ascii'), row['after'].encode('ascii')
        if body.count(old) != 1:
            raise ValueError('Expected exactly one original site: ' + row['id'])
        data = data[:start] + body.replace(old, new) + data[end:]
        applied.append(dict(row))
    return data, applied
