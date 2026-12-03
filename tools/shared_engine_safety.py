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
INTERSECTION_REWRITES = [
    {
        "id": "lintersect-x-differences",
        "file": "engine.c",
        "function": "lintersect",
        "before": "x21 = x2-x1; x34 = x3-x4;",
        "after": "x21 = (long)((unsigned long)x2-(unsigned long)x1); x34 = (long)((unsigned long)x3-(unsigned long)x4);",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "lintersect-y-differences",
        "file": "engine.c",
        "function": "lintersect",
        "before": "y21 = y2-y1; y34 = y3-y4;",
        "after": "y21 = (long)((unsigned long)y2-(unsigned long)y1); y34 = (long)((unsigned long)y3-(unsigned long)y4);",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "lintersect-denominator",
        "file": "engine.c",
        "function": "lintersect",
        "before": "bot = x21*y34 - y21*x34;",
        "after": "bot = (long)((unsigned long)x21*(unsigned long)y34-(unsigned long)y21*(unsigned long)x34);",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "lintersect-positive-numerator",
        "file": "engine.c",
        "function": "lintersect",
        "before": "x31 = x3-x1; y31 = y3-y1;\n\t\ttopt = x31*y34 - y31*x34; if ((topt < 0) || (topt >= bot)) return(0);",
        "after": "x31 = (long)((unsigned long)x3-(unsigned long)x1); y31 = (long)((unsigned long)y3-(unsigned long)y1);\n\t\ttopt = (long)((unsigned long)x31*(unsigned long)y34-(unsigned long)y31*(unsigned long)x34); if ((topt < 0) || (topt >= bot)) return(0);",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "lintersect-positive-edge-test",
        "file": "engine.c",
        "function": "lintersect",
        "before": "topu = x21*y31 - y21*x31; if ((topu < 0) || (topu >= bot)) return(0);",
        "after": "topu = (long)((unsigned long)x21*(unsigned long)y31-(unsigned long)y21*(unsigned long)x31); if ((topu < 0) || (topu >= bot)) return(0);",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "lintersect-negative-numerator",
        "file": "engine.c",
        "function": "lintersect",
        "before": "x31 = x3-x1; y31 = y3-y1;\n\t\ttopt = x31*y34 - y31*x34; if ((topt > 0) || (topt <= bot)) return(0);",
        "after": "x31 = (long)((unsigned long)x3-(unsigned long)x1); y31 = (long)((unsigned long)y3-(unsigned long)y1);\n\t\ttopt = (long)((unsigned long)x31*(unsigned long)y34-(unsigned long)y31*(unsigned long)x34); if ((topt > 0) || (topt <= bot)) return(0);",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "lintersect-negative-edge-test",
        "file": "engine.c",
        "function": "lintersect",
        "before": "topu = x21*y31 - y21*x31; if ((topu > 0) || (topu <= bot)) return(0);",
        "after": "topu = (long)((unsigned long)x21*(unsigned long)y31-(unsigned long)y21*(unsigned long)x31); if ((topu > 0) || (topu <= bot)) return(0);",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "lintersect-x-result",
        "file": "engine.c",
        "function": "lintersect",
        "before": "*intx = x1 + mulscale24(x21,t);",
        "after": "*intx = (long)((unsigned long)x1+(unsigned long)mulscale24(x21,t));",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "lintersect-y-result",
        "file": "engine.c",
        "function": "lintersect",
        "before": "*inty = y1 + mulscale24(y21,t);",
        "after": "*inty = (long)((unsigned long)y1+(unsigned long)mulscale24(y21,t));",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "lintersect-z-result",
        "file": "engine.c",
        "function": "lintersect",
        "before": "*intz = z1 + mulscale24(z2-z1,t);",
        "after": "*intz = (long)((unsigned long)z1+(unsigned long)mulscale24((long)((unsigned long)z2-(unsigned long)z1),t));",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "rintersect-edge-differences",
        "file": "engine.c",
        "function": "rintersect",
        "before": "x34 = x3-x4; y34 = y3-y4;",
        "after": "x34 = (long)((unsigned long)x3-(unsigned long)x4); y34 = (long)((unsigned long)y3-(unsigned long)y4);",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "rintersect-denominator",
        "file": "engine.c",
        "function": "rintersect",
        "before": "bot = vx*y34 - vy*x34;",
        "after": "bot = (long)((unsigned long)vx*(unsigned long)y34-(unsigned long)vy*(unsigned long)x34);",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "rintersect-positive-numerator",
        "file": "engine.c",
        "function": "rintersect",
        "before": "x31 = x3-x1; y31 = y3-y1;\n\t\ttopt = x31*y34 - y31*x34; if (topt < 0) return(0);",
        "after": "x31 = (long)((unsigned long)x3-(unsigned long)x1); y31 = (long)((unsigned long)y3-(unsigned long)y1);\n\t\ttopt = (long)((unsigned long)x31*(unsigned long)y34-(unsigned long)y31*(unsigned long)x34); if (topt < 0) return(0);",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "rintersect-positive-edge-test",
        "file": "engine.c",
        "function": "rintersect",
        "before": "topu = vx*y31 - vy*x31; if ((topu < 0) || (topu >= bot)) return(0);",
        "after": "topu = (long)((unsigned long)vx*(unsigned long)y31-(unsigned long)vy*(unsigned long)x31); if ((topu < 0) || (topu >= bot)) return(0);",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "rintersect-negative-numerator",
        "file": "engine.c",
        "function": "rintersect",
        "before": "x31 = x3-x1; y31 = y3-y1;\n\t\ttopt = x31*y34 - y31*x34; if (topt > 0) return(0);",
        "after": "x31 = (long)((unsigned long)x3-(unsigned long)x1); y31 = (long)((unsigned long)y3-(unsigned long)y1);\n\t\ttopt = (long)((unsigned long)x31*(unsigned long)y34-(unsigned long)y31*(unsigned long)x34); if (topt > 0) return(0);",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "rintersect-negative-edge-test",
        "file": "engine.c",
        "function": "rintersect",
        "before": "topu = vx*y31 - vy*x31; if ((topu > 0) || (topu <= bot)) return(0);",
        "after": "topu = (long)((unsigned long)vx*(unsigned long)y31-(unsigned long)vy*(unsigned long)x31); if ((topu > 0) || (topu <= bot)) return(0);",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "rintersect-x-result",
        "file": "engine.c",
        "function": "rintersect",
        "before": "*intx = x1 + mulscale16(vx,t);",
        "after": "*intx = (long)((unsigned long)x1+(unsigned long)mulscale16(vx,t));",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "rintersect-y-result",
        "file": "engine.c",
        "function": "rintersect",
        "before": "*inty = y1 + mulscale16(vy,t);",
        "after": "*inty = (long)((unsigned long)y1+(unsigned long)mulscale16(vy,t));",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "rintersect-z-result",
        "file": "engine.c",
        "function": "rintersect",
        "before": "*intz = z1 + mulscale16(vz,t);",
        "after": "*intz = (long)((unsigned long)z1+(unsigned long)mulscale16(vz,t));",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "rotatepoint-x-difference",
        "file": "engine.c",
        "function": "rotatepoint",
        "before": "x -= xpivot;",
        "after": "x = (long)((unsigned long)x-(unsigned long)xpivot);",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "rotatepoint-y-difference",
        "file": "engine.c",
        "function": "rotatepoint",
        "before": "y -= ypivot;",
        "after": "y = (long)((unsigned long)y-(unsigned long)ypivot);",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "rotatepoint-x-result",
        "file": "engine.c",
        "function": "rotatepoint",
        "before": "*x2 = dmulscale14(x,dacos,-y,dasin) + xpivot;",
        "after": "*x2 = (long)((unsigned long)dmulscale14(x,dacos,(long)(0UL-(unsigned long)y),dasin)+(unsigned long)xpivot);",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    },
    {
        "id": "rotatepoint-y-result",
        "file": "engine.c",
        "function": "rotatepoint",
        "before": "*y2 = dmulscale14(y,dacos,x,dasin) + ypivot;",
        "after": "*y2 = (long)((unsigned long)dmulscale14(y,dacos,x,dasin)+(unsigned long)ypivot);",
        "contract": "Coordinates, determinants, negation and final result additions use unsigned32 low-word operations before an explicit pinned signed32 interpretation. Existing signed comparisons remain signed. Assembly scale helpers and pointer bounds require their own review; no IDIV fault path or output alias behavior is removed."
    }
]
CLIPPING_REWRITES = [
    {
        "id": "clipinsidebox-distance",
        "file": "engine.c",
        "function": "clipinsidebox",
        "before": "r = (walldist<<1);",
        "after": "r = (long)((unsigned long)walldist<<1);",
        "contract": "All low-word sums, differences, distance doubling and products are evaluated in unsigned32 before the pinned signed32 interpretation. Each front-test product is reinterpreted separately before the signed comparison. Final boolean left shift has operand0 or1 and is defined. Wall indexes remain a separate memory/caller contract; no input guard or distance restriction is added."
    },
    {
        "id": "clipinsidebox-translated-1",
        "file": "engine.c",
        "function": "clipinsidebox",
        "before": "x1 = wal->x+walldist-x; y1 = wal->y+walldist-y;",
        "after": "x1 = (long)((unsigned long)wal->x+(unsigned long)walldist-(unsigned long)x); y1 = (long)((unsigned long)wal->y+(unsigned long)walldist-(unsigned long)y);",
        "contract": "All low-word sums, differences, distance doubling and products are evaluated in unsigned32 before the pinned signed32 interpretation. Each front-test product is reinterpreted separately before the signed comparison. Final boolean left shift has operand0 or1 and is defined. Wall indexes remain a separate memory/caller contract; no input guard or distance restriction is added."
    },
    {
        "id": "clipinsidebox-translated-2",
        "file": "engine.c",
        "function": "clipinsidebox",
        "before": "x2 = wal->x+walldist-x; y2 = wal->y+walldist-y;",
        "after": "x2 = (long)((unsigned long)wal->x+(unsigned long)walldist-(unsigned long)x); y2 = (long)((unsigned long)wal->y+(unsigned long)walldist-(unsigned long)y);",
        "contract": "All low-word sums, differences, distance doubling and products are evaluated in unsigned32 before the pinned signed32 interpretation. Each front-test product is reinterpreted separately before the signed comparison. Final boolean left shift has operand0 or1 and is defined. Wall indexes remain a separate memory/caller contract; no input guard or distance restriction is added."
    },
    {
        "id": "clipinsidebox-edge-differences",
        "file": "engine.c",
        "function": "clipinsidebox",
        "before": "x2 -= x1; y2 -= y1;",
        "after": "x2 = (long)((unsigned long)x2-(unsigned long)x1); y2 = (long)((unsigned long)y2-(unsigned long)y1);",
        "contract": "All low-word sums, differences, distance doubling and products are evaluated in unsigned32 before the pinned signed32 interpretation. Each front-test product is reinterpreted separately before the signed comparison. Final boolean left shift has operand0 or1 and is defined. Wall indexes remain a separate memory/caller contract; no input guard or distance restriction is added."
    },
    {
        "id": "clipinsidebox-front-test",
        "file": "engine.c",
        "function": "clipinsidebox",
        "before": "if (x2*(walldist-y1) >= y2*(walldist-x1))",
        "after": "if ((long)((unsigned long)x2*((unsigned long)walldist-(unsigned long)y1)) >= (long)((unsigned long)y2*((unsigned long)walldist-(unsigned long)x1)))",
        "contract": "All low-word sums, differences, distance doubling and products are evaluated in unsigned32 before the pinned signed32 interpretation. Each front-test product is reinterpreted separately before the signed comparison. Final boolean left shift has operand0 or1 and is defined. Wall indexes remain a separate memory/caller contract; no input guard or distance restriction is added."
    },
    {
        "id": "clipinsidebox-x2-branch-0",
        "file": "engine.c",
        "function": "clipinsidebox",
        "before": "if (x2 > 0) x2 *= (0-y1); else x2 *= (r-y1);",
        "after": "if (x2 > 0) x2 = (long)((unsigned long)x2*(0UL-(unsigned long)y1)); else x2 = (long)((unsigned long)x2*((unsigned long)r-(unsigned long)y1));",
        "contract": "All low-word sums, differences, distance doubling and products are evaluated in unsigned32 before the pinned signed32 interpretation. Each front-test product is reinterpreted separately before the signed comparison. Final boolean left shift has operand0 or1 and is defined. Wall indexes remain a separate memory/caller contract; no input guard or distance restriction is added."
    },
    {
        "id": "clipinsidebox-x2-branch-r",
        "file": "engine.c",
        "function": "clipinsidebox",
        "before": "if (x2 > 0) x2 *= (r-y1); else x2 *= (0-y1);",
        "after": "if (x2 > 0) x2 = (long)((unsigned long)x2*((unsigned long)r-(unsigned long)y1)); else x2 = (long)((unsigned long)x2*(0UL-(unsigned long)y1));",
        "contract": "All low-word sums, differences, distance doubling and products are evaluated in unsigned32 before the pinned signed32 interpretation. Each front-test product is reinterpreted separately before the signed comparison. Final boolean left shift has operand0 or1 and is defined. Wall indexes remain a separate memory/caller contract; no input guard or distance restriction is added."
    },
    {
        "id": "clipinsidebox-y2-branch-0",
        "file": "engine.c",
        "function": "clipinsidebox",
        "before": "if (y2 > 0) y2 *= (0-x1); else y2 *= (r-x1);",
        "after": "if (y2 > 0) y2 = (long)((unsigned long)y2*(0UL-(unsigned long)x1)); else y2 = (long)((unsigned long)y2*((unsigned long)r-(unsigned long)x1));",
        "contract": "All low-word sums, differences, distance doubling and products are evaluated in unsigned32 before the pinned signed32 interpretation. Each front-test product is reinterpreted separately before the signed comparison. Final boolean left shift has operand0 or1 and is defined. Wall indexes remain a separate memory/caller contract; no input guard or distance restriction is added."
    },
    {
        "id": "clipinsidebox-y2-branch-r",
        "file": "engine.c",
        "function": "clipinsidebox",
        "before": "if (y2 > 0) y2 *= (r-x1); else y2 *= (0-x1);",
        "after": "if (y2 > 0) y2 = (long)((unsigned long)y2*((unsigned long)r-(unsigned long)x1)); else y2 = (long)((unsigned long)y2*(0UL-(unsigned long)x1));",
        "contract": "All low-word sums, differences, distance doubling and products are evaluated in unsigned32 before the pinned signed32 interpretation. Each front-test product is reinterpreted separately before the signed comparison. Final boolean left shift has operand0 or1 and is defined. Wall indexes remain a separate memory/caller contract; no input guard or distance restriction is added."
    },
    {
        "id": "clipinsideboxline-distance",
        "file": "engine.c",
        "function": "clipinsideboxline",
        "before": "r = (walldist<<1);",
        "after": "r = (long)((unsigned long)walldist<<1);",
        "contract": "All low-word sums, differences, distance doubling and products are evaluated in unsigned32 before the pinned signed32 interpretation. Each front-test product is reinterpreted separately before the signed comparison. Final boolean left shift has operand0 or1 and is defined. Wall indexes remain a separate memory/caller contract; no input guard or distance restriction is added."
    },
    {
        "id": "clipinsideboxline-x-translated",
        "file": "engine.c",
        "function": "clipinsideboxline",
        "before": "x1 += walldist-x; x2 += walldist-x;",
        "after": "x1 = (long)((unsigned long)x1+((unsigned long)walldist-(unsigned long)x)); x2 = (long)((unsigned long)x2+((unsigned long)walldist-(unsigned long)x));",
        "contract": "All low-word sums, differences, distance doubling and products are evaluated in unsigned32 before the pinned signed32 interpretation. Each front-test product is reinterpreted separately before the signed comparison. Final boolean left shift has operand0 or1 and is defined. Wall indexes remain a separate memory/caller contract; no input guard or distance restriction is added."
    },
    {
        "id": "clipinsideboxline-y-translated",
        "file": "engine.c",
        "function": "clipinsideboxline",
        "before": "y1 += walldist-y; y2 += walldist-y;",
        "after": "y1 = (long)((unsigned long)y1+((unsigned long)walldist-(unsigned long)y)); y2 = (long)((unsigned long)y2+((unsigned long)walldist-(unsigned long)y));",
        "contract": "All low-word sums, differences, distance doubling and products are evaluated in unsigned32 before the pinned signed32 interpretation. Each front-test product is reinterpreted separately before the signed comparison. Final boolean left shift has operand0 or1 and is defined. Wall indexes remain a separate memory/caller contract; no input guard or distance restriction is added."
    },
    {
        "id": "clipinsideboxline-edge-differences",
        "file": "engine.c",
        "function": "clipinsideboxline",
        "before": "x2 -= x1; y2 -= y1;",
        "after": "x2 = (long)((unsigned long)x2-(unsigned long)x1); y2 = (long)((unsigned long)y2-(unsigned long)y1);",
        "contract": "All low-word sums, differences, distance doubling and products are evaluated in unsigned32 before the pinned signed32 interpretation. Each front-test product is reinterpreted separately before the signed comparison. Final boolean left shift has operand0 or1 and is defined. Wall indexes remain a separate memory/caller contract; no input guard or distance restriction is added."
    },
    {
        "id": "clipinsideboxline-front-test",
        "file": "engine.c",
        "function": "clipinsideboxline",
        "before": "if (x2*(walldist-y1) >= y2*(walldist-x1))",
        "after": "if ((long)((unsigned long)x2*((unsigned long)walldist-(unsigned long)y1)) >= (long)((unsigned long)y2*((unsigned long)walldist-(unsigned long)x1)))",
        "contract": "All low-word sums, differences, distance doubling and products are evaluated in unsigned32 before the pinned signed32 interpretation. Each front-test product is reinterpreted separately before the signed comparison. Final boolean left shift has operand0 or1 and is defined. Wall indexes remain a separate memory/caller contract; no input guard or distance restriction is added."
    },
    {
        "id": "clipinsideboxline-x2-branch-0",
        "file": "engine.c",
        "function": "clipinsideboxline",
        "before": "if (x2 > 0) x2 *= (0-y1); else x2 *= (r-y1);",
        "after": "if (x2 > 0) x2 = (long)((unsigned long)x2*(0UL-(unsigned long)y1)); else x2 = (long)((unsigned long)x2*((unsigned long)r-(unsigned long)y1));",
        "contract": "All low-word sums, differences, distance doubling and products are evaluated in unsigned32 before the pinned signed32 interpretation. Each front-test product is reinterpreted separately before the signed comparison. Final boolean left shift has operand0 or1 and is defined. Wall indexes remain a separate memory/caller contract; no input guard or distance restriction is added."
    },
    {
        "id": "clipinsideboxline-x2-branch-r",
        "file": "engine.c",
        "function": "clipinsideboxline",
        "before": "if (x2 > 0) x2 *= (r-y1); else x2 *= (0-y1);",
        "after": "if (x2 > 0) x2 = (long)((unsigned long)x2*((unsigned long)r-(unsigned long)y1)); else x2 = (long)((unsigned long)x2*(0UL-(unsigned long)y1));",
        "contract": "All low-word sums, differences, distance doubling and products are evaluated in unsigned32 before the pinned signed32 interpretation. Each front-test product is reinterpreted separately before the signed comparison. Final boolean left shift has operand0 or1 and is defined. Wall indexes remain a separate memory/caller contract; no input guard or distance restriction is added."
    },
    {
        "id": "clipinsideboxline-y2-branch-0",
        "file": "engine.c",
        "function": "clipinsideboxline",
        "before": "if (y2 > 0) y2 *= (0-x1); else y2 *= (r-x1);",
        "after": "if (y2 > 0) y2 = (long)((unsigned long)y2*(0UL-(unsigned long)x1)); else y2 = (long)((unsigned long)y2*((unsigned long)r-(unsigned long)x1));",
        "contract": "All low-word sums, differences, distance doubling and products are evaluated in unsigned32 before the pinned signed32 interpretation. Each front-test product is reinterpreted separately before the signed comparison. Final boolean left shift has operand0 or1 and is defined. Wall indexes remain a separate memory/caller contract; no input guard or distance restriction is added."
    },
    {
        "id": "clipinsideboxline-y2-branch-r",
        "file": "engine.c",
        "function": "clipinsideboxline",
        "before": "if (y2 > 0) y2 *= (r-x1); else y2 *= (0-x1);",
        "after": "if (y2 > 0) y2 = (long)((unsigned long)y2*((unsigned long)r-(unsigned long)x1)); else y2 = (long)((unsigned long)y2*(0UL-(unsigned long)x1));",
        "contract": "All low-word sums, differences, distance doubling and products are evaluated in unsigned32 before the pinned signed32 interpretation. Each front-test product is reinterpreted separately before the signed comparison. Final boolean left shift has operand0 or1 and is defined. Wall indexes remain a separate memory/caller contract; no input guard or distance restriction is added."
    }
]
RAY_REWRITES = [
    {
        "id": "keepaway-x-difference",
        "file": "engine.c",
        "function": "keepaway",
        "before": "dx = clipit[w].x2-x1;",
        "after": "dx = (long)((unsigned long)clipit[w].x2-(unsigned long)x1);",
        "contract": "Coordinate differences, determinants, point updates and distance sums wrap in unsigned32 before pinned signed32 interpretation. Signed comparisons and the original ksgn/klabs/scale machine operations remain unchanged, including INT_MIN and IDIV-fault behavior. Caller array/output bounds, aliasing and possible nontermination remain separate contracts; no guard or iteration cap is added."
    },
    {
        "id": "keepaway-y-difference",
        "file": "engine.c",
        "function": "keepaway",
        "before": "dy = clipit[w].y2-y1;",
        "after": "dy = (long)((unsigned long)clipit[w].y2-(unsigned long)y1);",
        "contract": "Coordinate differences, determinants, point updates and distance sums wrap in unsigned32 before pinned signed32 interpretation. Signed comparisons and the original ksgn/klabs/scale machine operations remain unchanged, including INT_MIN and IDIV-fault behavior. Caller array/output bounds, aliasing and possible nontermination remain separate contracts; no guard or iteration cap is added."
    },
    {
        "id": "keepaway-normal-negation",
        "file": "engine.c",
        "function": "keepaway",
        "before": "ox = ksgn(-dy);",
        "after": "ox = ksgn((long)(0UL-(unsigned long)dy));",
        "contract": "Coordinate differences, determinants, point updates and distance sums wrap in unsigned32 before pinned signed32 interpretation. Signed comparisons and the original ksgn/klabs/scale machine operations remain unchanged, including INT_MIN and IDIV-fault behavior. Caller array/output bounds, aliasing and possible nontermination remain separate contracts; no guard or iteration cap is added."
    },
    {
        "id": "keepaway-side-test",
        "file": "engine.c",
        "function": "keepaway",
        "before": "if (dx*(*y-y1) > (*x-x1)*dy)",
        "after": "if ((long)((unsigned long)dx*(unsigned long)((long)((unsigned long)*y-(unsigned long)y1))) > (long)((unsigned long)((long)((unsigned long)*x-(unsigned long)x1))*(unsigned long)dy))",
        "contract": "Coordinate differences, determinants, point updates and distance sums wrap in unsigned32 before pinned signed32 interpretation. Signed comparisons and the original ksgn/klabs/scale machine operations remain unchanged, including INT_MIN and IDIV-fault behavior. Caller array/output bounds, aliasing and possible nontermination remain separate contracts; no guard or iteration cap is added."
    },
    {
        "id": "keepaway-point-update",
        "file": "engine.c",
        "function": "keepaway",
        "before": "if (first == 0) *x += ox; else *y += oy;",
        "after": "if (first == 0) *x = (long)((unsigned long)*x+(unsigned long)ox); else *y = (long)((unsigned long)*y+(unsigned long)oy);",
        "contract": "Coordinate differences, determinants, point updates and distance sums wrap in unsigned32 before pinned signed32 interpretation. Signed comparisons and the original ksgn/klabs/scale machine operations remain unchanged, including INT_MIN and IDIV-fault behavior. Caller array/output bounds, aliasing and possible nontermination remain separate contracts; no guard or iteration cap is added."
    },
    {
        "id": "raytrace-x-edge",
        "file": "engine.c",
        "function": "raytrace",
        "before": "x21 = x2-x1;",
        "after": "x21 = (long)((unsigned long)x2-(unsigned long)x1);",
        "contract": "Coordinate differences, determinants, point updates and distance sums wrap in unsigned32 before pinned signed32 interpretation. Signed comparisons and the original ksgn/klabs/scale machine operations remain unchanged, including INT_MIN and IDIV-fault behavior. Caller array/output bounds, aliasing and possible nontermination remain separate contracts; no guard or iteration cap is added."
    },
    {
        "id": "raytrace-y-edge",
        "file": "engine.c",
        "function": "raytrace",
        "before": "y21 = y2-y1;",
        "after": "y21 = (long)((unsigned long)y2-(unsigned long)y1);",
        "contract": "Coordinate differences, determinants, point updates and distance sums wrap in unsigned32 before pinned signed32 interpretation. Signed comparisons and the original ksgn/klabs/scale machine operations remain unchanged, including INT_MIN and IDIV-fault behavior. Caller array/output bounds, aliasing and possible nontermination remain separate contracts; no guard or iteration cap is added."
    },
    {
        "id": "raytrace-numerator",
        "file": "engine.c",
        "function": "raytrace",
        "before": "topu = x21*(y3-y1) - (x3-x1)*y21;",
        "after": "topu = (long)((unsigned long)x21*(unsigned long)((long)((unsigned long)y3-(unsigned long)y1))-(unsigned long)((long)((unsigned long)x3-(unsigned long)x1))*(unsigned long)y21);",
        "contract": "Coordinate differences, determinants, point updates and distance sums wrap in unsigned32 before pinned signed32 interpretation. Signed comparisons and the original ksgn/klabs/scale machine operations remain unchanged, including INT_MIN and IDIV-fault behavior. Caller array/output bounds, aliasing and possible nontermination remain separate contracts; no guard or iteration cap is added."
    },
    {
        "id": "raytrace-endpoint-side",
        "file": "engine.c",
        "function": "raytrace",
        "before": "if (x21*(*y4-y1) > (*x4-x1)*y21)",
        "after": "if ((long)((unsigned long)x21*(unsigned long)((long)((unsigned long)*y4-(unsigned long)y1))) > (long)((unsigned long)((long)((unsigned long)*x4-(unsigned long)x1))*(unsigned long)y21))",
        "contract": "Coordinate differences, determinants, point updates and distance sums wrap in unsigned32 before pinned signed32 interpretation. Signed comparisons and the original ksgn/klabs/scale machine operations remain unchanged, including INT_MIN and IDIV-fault behavior. Caller array/output bounds, aliasing and possible nontermination remain separate contracts; no guard or iteration cap is added."
    },
    {
        "id": "raytrace-ray-differences",
        "file": "engine.c",
        "function": "raytrace",
        "before": "x43 = *x4-x3; y43 = *y4-y3;",
        "after": "x43 = (long)((unsigned long)*x4-(unsigned long)x3); y43 = (long)((unsigned long)*y4-(unsigned long)y3);",
        "contract": "Coordinate differences, determinants, point updates and distance sums wrap in unsigned32 before pinned signed32 interpretation. Signed comparisons and the original ksgn/klabs/scale machine operations remain unchanged, including INT_MIN and IDIV-fault behavior. Caller array/output bounds, aliasing and possible nontermination remain separate contracts; no guard or iteration cap is added."
    },
    {
        "id": "raytrace-edge-side-1",
        "file": "engine.c",
        "function": "raytrace",
        "before": "if (x43*(y1-y3) > (x1-x3)*y43)",
        "after": "if ((long)((unsigned long)x43*(unsigned long)((long)((unsigned long)y1-(unsigned long)y3))) > (long)((unsigned long)((long)((unsigned long)x1-(unsigned long)x3))*(unsigned long)y43))",
        "contract": "Coordinate differences, determinants, point updates and distance sums wrap in unsigned32 before pinned signed32 interpretation. Signed comparisons and the original ksgn/klabs/scale machine operations remain unchanged, including INT_MIN and IDIV-fault behavior. Caller array/output bounds, aliasing and possible nontermination remain separate contracts; no guard or iteration cap is added."
    },
    {
        "id": "raytrace-edge-side-2",
        "file": "engine.c",
        "function": "raytrace",
        "before": "if (x43*(y2-y3) <= (x2-x3)*y43)",
        "after": "if ((long)((unsigned long)x43*(unsigned long)((long)((unsigned long)y2-(unsigned long)y3))) <= (long)((unsigned long)((long)((unsigned long)x2-(unsigned long)x3))*(unsigned long)y43))",
        "contract": "Coordinate differences, determinants, point updates and distance sums wrap in unsigned32 before pinned signed32 interpretation. Signed comparisons and the original ksgn/klabs/scale machine operations remain unchanged, including INT_MIN and IDIV-fault behavior. Caller array/output bounds, aliasing and possible nontermination remain separate contracts; no guard or iteration cap is added."
    },
    {
        "id": "raytrace-denominator",
        "file": "engine.c",
        "function": "raytrace",
        "before": "bot = x43*y21 - x21*y43;",
        "after": "bot = (long)((unsigned long)x43*(unsigned long)y21-(unsigned long)x21*(unsigned long)y43);",
        "contract": "Coordinate differences, determinants, point updates and distance sums wrap in unsigned32 before pinned signed32 interpretation. Signed comparisons and the original ksgn/klabs/scale machine operations remain unchanged, including INT_MIN and IDIV-fault behavior. Caller array/output bounds, aliasing and possible nontermination remain separate contracts; no guard or iteration cap is added."
    },
    {
        "id": "raytrace-x-result",
        "file": "engine.c",
        "function": "raytrace",
        "before": "nintx = x3 + scale(x43,topu,bot);",
        "after": "nintx = (long)((unsigned long)x3+(unsigned long)scale(x43,topu,bot));",
        "contract": "Coordinate differences, determinants, point updates and distance sums wrap in unsigned32 before pinned signed32 interpretation. Signed comparisons and the original ksgn/klabs/scale machine operations remain unchanged, including INT_MIN and IDIV-fault behavior. Caller array/output bounds, aliasing and possible nontermination remain separate contracts; no guard or iteration cap is added."
    },
    {
        "id": "raytrace-y-result",
        "file": "engine.c",
        "function": "raytrace",
        "before": "ninty = y3 + scale(y43,topu,bot);",
        "after": "ninty = (long)((unsigned long)y3+(unsigned long)scale(y43,topu,bot));",
        "contract": "Coordinate differences, determinants, point updates and distance sums wrap in unsigned32 before pinned signed32 interpretation. Signed comparisons and the original ksgn/klabs/scale machine operations remain unchanged, including INT_MIN and IDIV-fault behavior. Caller array/output bounds, aliasing and possible nontermination remain separate contracts; no guard or iteration cap is added."
    },
    {
        "id": "raytrace-retry-side",
        "file": "engine.c",
        "function": "raytrace",
        "before": "while (x21*(ninty-y1) <= (nintx-x1)*y21)",
        "after": "while ((long)((unsigned long)x21*(unsigned long)((long)((unsigned long)ninty-(unsigned long)y1))) <= (long)((unsigned long)((long)((unsigned long)nintx-(unsigned long)x1))*(unsigned long)y21))",
        "contract": "Coordinate differences, determinants, point updates and distance sums wrap in unsigned32 before pinned signed32 interpretation. Signed comparisons and the original ksgn/klabs/scale machine operations remain unchanged, including INT_MIN and IDIV-fault behavior. Caller array/output bounds, aliasing and possible nontermination remain separate contracts; no guard or iteration cap is added."
    },
    {
        "id": "raytrace-distance-test",
        "file": "engine.c",
        "function": "raytrace",
        "before": "if (klabs(x3-nintx)+klabs(y3-ninty) < klabs(x3-*x4)+klabs(y3-*y4))",
        "after": "if ((long)((unsigned long)klabs((long)((unsigned long)x3-(unsigned long)nintx))+(unsigned long)klabs((long)((unsigned long)y3-(unsigned long)ninty))) < (long)((unsigned long)klabs((long)((unsigned long)x3-(unsigned long)*x4))+(unsigned long)klabs((long)((unsigned long)y3-(unsigned long)*y4))))",
        "contract": "Coordinate differences, determinants, point updates and distance sums wrap in unsigned32 before pinned signed32 interpretation. Signed comparisons and the original ksgn/klabs/scale machine operations remain unchanged, including INT_MIN and IDIV-fault behavior. Caller array/output bounds, aliasing and possible nontermination remain separate contracts; no guard or iteration cap is added."
    }
]
VISIBILITY_REWRITES = [
    {
        "id": "cansee-ray-differences",
        "file": "engine.c",
        "function": "cansee",
        "before": "x21 = x2-x1; y21 = y2-y1; z21 = z2-z1;",
        "after": "x21 = (long)((unsigned long)x2-(unsigned long)x1); y21 = (long)((unsigned long)y2-(unsigned long)y1); z21 = (long)((unsigned long)z2-(unsigned long)z1);",
        "contract": "Coordinate differences, determinants and result sums are unsigned32 low-word operations before the pinned signed32 interpretation. Existing signed filtering and fixed-point helpers remain unchanged. Sector/wall/worklist memory bounds and initialization are separate integration requirements; no cap, pointer guard or narrowed native continuation is introduced."
    },
    {
        "id": "cansee-x-wall-differences",
        "file": "engine.c",
        "function": "cansee",
        "before": "x31 = wal->x-x1; x34 = wal->x-wal2->x;",
        "after": "x31 = (long)((unsigned long)wal->x-(unsigned long)x1); x34 = (long)((unsigned long)wal->x-(unsigned long)wal2->x);",
        "contract": "Coordinate differences, determinants and result sums are unsigned32 low-word operations before the pinned signed32 interpretation. Existing signed filtering and fixed-point helpers remain unchanged. Sector/wall/worklist memory bounds and initialization are separate integration requirements; no cap, pointer guard or narrowed native continuation is introduced."
    },
    {
        "id": "cansee-y-wall-differences",
        "file": "engine.c",
        "function": "cansee",
        "before": "y31 = wal->y-y1; y34 = wal->y-wal2->y;",
        "after": "y31 = (long)((unsigned long)wal->y-(unsigned long)y1); y34 = (long)((unsigned long)wal->y-(unsigned long)wal2->y);",
        "contract": "Coordinate differences, determinants and result sums are unsigned32 low-word operations before the pinned signed32 interpretation. Existing signed filtering and fixed-point helpers remain unchanged. Sector/wall/worklist memory bounds and initialization are separate integration requirements; no cap, pointer guard or narrowed native continuation is introduced."
    },
    {
        "id": "cansee-denominator",
        "file": "engine.c",
        "function": "cansee",
        "before": "bot = y21*x34-x21*y34;",
        "after": "bot = (long)((unsigned long)y21*(unsigned long)x34-(unsigned long)x21*(unsigned long)y34);",
        "contract": "Coordinate differences, determinants and result sums are unsigned32 low-word operations before the pinned signed32 interpretation. Existing signed filtering and fixed-point helpers remain unchanged. Sector/wall/worklist memory bounds and initialization are separate integration requirements; no cap, pointer guard or narrowed native continuation is introduced."
    },
    {
        "id": "cansee-wall-parameter",
        "file": "engine.c",
        "function": "cansee",
        "before": "t = y21*x31-x21*y31;",
        "after": "t = (long)((unsigned long)y21*(unsigned long)x31-(unsigned long)x21*(unsigned long)y31);",
        "contract": "Coordinate differences, determinants and result sums are unsigned32 low-word operations before the pinned signed32 interpretation. Existing signed filtering and fixed-point helpers remain unchanged. Sector/wall/worklist memory bounds and initialization are separate integration requirements; no cap, pointer guard or narrowed native continuation is introduced."
    },
    {
        "id": "cansee-ray-parameter",
        "file": "engine.c",
        "function": "cansee",
        "before": "t = y31*x34-x31*y34;",
        "after": "t = (long)((unsigned long)y31*(unsigned long)x34-(unsigned long)x31*(unsigned long)y34);",
        "contract": "Coordinate differences, determinants and result sums are unsigned32 low-word operations before the pinned signed32 interpretation. Existing signed filtering and fixed-point helpers remain unchanged. Sector/wall/worklist memory bounds and initialization are separate integration requirements; no cap, pointer guard or narrowed native continuation is introduced."
    },
    {
        "id": "cansee-x-result",
        "file": "engine.c",
        "function": "cansee",
        "before": "x = x1 + mulscale24(x21,t);",
        "after": "x = (long)((unsigned long)x1+(unsigned long)mulscale24(x21,t));",
        "contract": "Coordinate differences, determinants and result sums are unsigned32 low-word operations before the pinned signed32 interpretation. Existing signed filtering and fixed-point helpers remain unchanged. Sector/wall/worklist memory bounds and initialization are separate integration requirements; no cap, pointer guard or narrowed native continuation is introduced."
    },
    {
        "id": "cansee-y-result",
        "file": "engine.c",
        "function": "cansee",
        "before": "y = y1 + mulscale24(y21,t);",
        "after": "y = (long)((unsigned long)y1+(unsigned long)mulscale24(y21,t));",
        "contract": "Coordinate differences, determinants and result sums are unsigned32 low-word operations before the pinned signed32 interpretation. Existing signed filtering and fixed-point helpers remain unchanged. Sector/wall/worklist memory bounds and initialization are separate integration requirements; no cap, pointer guard or narrowed native continuation is introduced."
    },
    {
        "id": "cansee-z-result",
        "file": "engine.c",
        "function": "cansee",
        "before": "z = z1 + mulscale24(z21,t);",
        "after": "z = (long)((unsigned long)z1+(unsigned long)mulscale24(z21,t));",
        "contract": "Coordinate differences, determinants and result sums are unsigned32 low-word operations before the pinned signed32 interpretation. Existing signed filtering and fixed-point helpers remain unchanged. Sector/wall/worklist memory bounds and initialization are separate integration requirements; no cap, pointer guard or narrowed native continuation is introduced."
    }
]
MISC_REWRITES = [
    {
        "id": "mirror-angle-word",
        "file": "engine.c",
        "function": "preparemirror",
        "before": "*tang = (((getangle(dx,dy)<<1)-daang)&2047);",
        "after": "*tang = (((unsigned long)getangle(dx,dy)<<1)-(unsigned long)(long)daang)&2047UL;",
        "contract": "Shift and angle subtraction use modulo unsigned32, followed by mask2047. The result0..2047 is representable in short without narrowing dependence. No assumption about the called getangle result is required for these operations; its own memory/table semantics remain separate."
    },
    {
        "id": "krand-modular-step",
        "file": "engine.c",
        "function": "krand",
        "before": "randomseed = (randomseed*27584621)+1;",
        "after": "randomseed = (long)((unsigned long)randomseed*27584621UL+1UL);",
        "contract": "The initialized signed32 seed is interpreted as its unsigned32 representation before multiply/add. Both operations wrap modulo 2^32, followed by the pinned signed32 cast. The existing unsigned right shift returns bits16..31. All 2^32 initial seed words are supported; no signed overflow or new seed restriction."
    },
    {
        "id": "palette-shade-sum",
        "file": "engine.c",
        "function": "getpalookup",
        "before": "dashade+(davis>>8)",
        "after": "(long)((unsigned long)dashade+(unsigned long)(davis>>8))",
        "contract": "Pinned signed right shift retains native SAR8. Add the sign-extended shifted word and dashade modulo 2^32, then interpret signed32 before the original signed min/max comparisons. numpalookups is short, so subtracting one is representable even for -32768. No palette-count or shade clamp is added."
    },
    {
        "id": "mirror-x-delta",
        "file": "engine.c",
        "function": "preparemirror",
        "before": "dx = wall[wall[dawall].point2].x-x;",
        "after": "dx = (long)((unsigned long)wall[wall[dawall].point2].x-(unsigned long)x);",
        "contract": "Coordinate differences, products, shifts and output sums use unsigned32 modulo arithmetic before the pinned signed32 interpretation. Existing scale helper preserves its full signed numerator/divisor and native division faults. This expression review does not prove wall/sector/output/screen memory bounds, rendering initialization or helper/API ABI integration; no returning native path is excluded."
    },
    {
        "id": "mirror-y-delta",
        "file": "engine.c",
        "function": "preparemirror",
        "before": "dy = wall[wall[dawall].point2].y-y;",
        "after": "dy = (long)((unsigned long)wall[wall[dawall].point2].y-(unsigned long)y);",
        "contract": "Coordinate differences, products, shifts and output sums use unsigned32 modulo arithmetic before the pinned signed32 interpretation. Existing scale helper preserves its full signed numerator/divisor and native division faults. This expression review does not prove wall/sector/output/screen memory bounds, rendering initialization or helper/API ABI integration; no returning native path is excluded."
    },
    {
        "id": "mirror-length-square",
        "file": "engine.c",
        "function": "preparemirror",
        "before": "j = dx*dx + dy*dy;",
        "after": "j = (long)((unsigned long)dx*(unsigned long)dx + (unsigned long)dy*(unsigned long)dy);",
        "contract": "Coordinate differences, products, shifts and output sums use unsigned32 modulo arithmetic before the pinned signed32 interpretation. Existing scale helper preserves its full signed numerator/divisor and native division faults. This expression review does not prove wall/sector/output/screen memory bounds, rendering initialization or helper/API ABI integration; no returning native path is excluded."
    },
    {
        "id": "mirror-projection",
        "file": "engine.c",
        "function": "preparemirror",
        "before": "i = (((dax-x)*dx + (day-y)*dy)<<1);",
        "after": "i = (long)((((unsigned long)dax-(unsigned long)x)*(unsigned long)dx + ((unsigned long)day-(unsigned long)y)*(unsigned long)dy)<<1);",
        "contract": "Coordinate differences, products, shifts and output sums use unsigned32 modulo arithmetic before the pinned signed32 interpretation. Existing scale helper preserves its full signed numerator/divisor and native division faults. This expression review does not prove wall/sector/output/screen memory bounds, rendering initialization or helper/API ABI integration; no returning native path is excluded."
    },
    {
        "id": "mirror-x-result",
        "file": "engine.c",
        "function": "preparemirror",
        "before": "*tposx = (x<<1) + scale(dx,i,j) - dax;",
        "after": "*tposx = (long)(((unsigned long)x<<1) + (unsigned long)scale(dx,i,j) - (unsigned long)dax);",
        "contract": "Coordinate differences, products, shifts and output sums use unsigned32 modulo arithmetic before the pinned signed32 interpretation. Existing scale helper preserves its full signed numerator/divisor and native division faults. This expression review does not prove wall/sector/output/screen memory bounds, rendering initialization or helper/API ABI integration; no returning native path is excluded."
    },
    {
        "id": "mirror-y-result",
        "file": "engine.c",
        "function": "preparemirror",
        "before": "*tposy = (y<<1) + scale(dy,i,j) - day;",
        "after": "*tposy = (long)(((unsigned long)y<<1) + (unsigned long)scale(dy,i,j) - (unsigned long)day);",
        "contract": "Coordinate differences, products, shifts and output sums use unsigned32 modulo arithmetic before the pinned signed32 interpretation. Existing scale helper preserves its full signed numerator/divisor and native division faults. This expression review does not prove wall/sector/output/screen memory bounds, rendering initialization or helper/API ABI integration; no returning native path is excluded."
    },
    {
        "id": "mirror-horizon",
        "file": "engine.c",
        "function": "preparemirror",
        "before": "mirthoriz = scale(dahoriz-100,windowx2-windowx1,320)+((windowy1+windowy2)>>1);",
        "after": "mirthoriz = (long)((unsigned long)scale((long)((unsigned long)dahoriz-100UL),(long)((unsigned long)windowx2-(unsigned long)windowx1),320)+(unsigned long)((long)((unsigned long)windowy1+(unsigned long)windowy2)>>1));",
        "contract": "Coordinate differences, products, shifts and output sums use unsigned32 modulo arithmetic before the pinned signed32 interpretation. Existing scale helper preserves its full signed numerator/divisor and native division faults. This expression review does not prove wall/sector/output/screen memory bounds, rendering initialization or helper/API ABI integration; no returning native path is excluded."
    },
    {
        "id": "mirror-height-test",
        "file": "engine.c",
        "function": "preparemirror",
        "before": "if ((daz<<1) > sector[dasector].ceilingz+sector[dasector].floorz)",
        "after": "if ((long)((unsigned long)daz<<1) > (long)((unsigned long)sector[dasector].ceilingz+(unsigned long)sector[dasector].floorz))",
        "contract": "Coordinate differences, products, shifts and output sums use unsigned32 modulo arithmetic before the pinned signed32 interpretation. Existing scale helper preserves its full signed numerator/divisor and native division faults. This expression review does not prove wall/sector/output/screen memory bounds, rendering initialization or helper/API ABI integration; no returning native path is excluded."
    },
    {
        "id": "mirror-horizon-step",
        "file": "engine.c",
        "function": "preparemirror",
        "before": "mirthoriz--; else mirthoriz++;",
        "after": "mirthoriz = (long)((unsigned long)mirthoriz-1UL); else mirthoriz = (long)((unsigned long)mirthoriz+1UL);",
        "contract": "Coordinate differences, products, shifts and output sums use unsigned32 modulo arithmetic before the pinned signed32 interpretation. Existing scale helper preserves its full signed numerator/divisor and native division faults. This expression review does not prove wall/sector/output/screen memory bounds, rendering initialization or helper/API ABI integration; no returning native path is excluded."
    },
    {
        "id": "mirror-clear-span",
        "file": "engine.c",
        "function": "preparemirror",
        "before": "windowx2-windowx1+1,0xffffffff",
        "after": "(long)((unsigned long)windowx2-(unsigned long)windowx1+1UL),0xffffffff",
        "contract": "Coordinate differences, products, shifts and output sums use unsigned32 modulo arithmetic before the pinned signed32 interpretation. Existing scale helper preserves its full signed numerator/divisor and native division faults. This expression review does not prove wall/sector/output/screen memory bounds, rendering initialization or helper/API ABI integration; no returning native path is excluded."
    },
    {
        "id": "mirror-clear-address",
        "file": "engine.c",
        "function": "preparemirror",
        "before": "frameplace+ylookup[mirthoriz]+windowx1",
        "after": "(long)((unsigned long)frameplace+(unsigned long)ylookup[mirthoriz]+(unsigned long)windowx1)",
        "contract": "Coordinate differences, products, shifts and output sums use unsigned32 modulo arithmetic before the pinned signed32 interpretation. Existing scale helper preserves its full signed numerator/divisor and native division faults. This expression review does not prove wall/sector/output/screen memory bounds, rendering initialization or helper/API ABI integration; no returning native path is excluded."
    }
]
COLOR_REWRITES = [
    {
        "id": "color-distance-r",
        "file": "engine.c",
        "function": "initfastcolorlookup",
        "before": "j*rscale",
        "after": "(long)((unsigned long)j*(unsigned long)rscale)",
        "contract": "Unsigned32 products/sums/differences retain native low words before the pinned signed32 interpretation. This removes arithmetic overflow without proving the separate color/grid/link/table array bounds or initializer/caller ordering. No component clamp, graph cap or recovery path is introduced."
    },
    {
        "id": "color-distance-g",
        "file": "engine.c",
        "function": "initfastcolorlookup",
        "before": "j*gscale",
        "after": "(long)((unsigned long)j*(unsigned long)gscale)",
        "contract": "Unsigned32 products/sums/differences retain native low words before the pinned signed32 interpretation. This removes arithmetic overflow without proving the separate color/grid/link/table array bounds or initializer/caller ordering. No component clamp, graph cap or recovery path is introduced."
    },
    {
        "id": "color-distance-b",
        "file": "engine.c",
        "function": "initfastcolorlookup",
        "before": "j*bscale",
        "after": "(long)((unsigned long)j*(unsigned long)bscale)",
        "contract": "Unsigned32 products/sums/differences retain native low words before the pinned signed32 interpretation. This removes arithmetic overflow without proving the separate color/grid/link/table array bounds or initializer/caller ordering. No component clamp, graph cap or recovery path is introduced."
    },
    {
        "id": "initfastcolorlookup-reverse-cursor",
        "file": "engine.c",
        "function": "initfastcolorlookup",
        "before": "pal1-=3",
        "after": "pal1=(char *)((unsigned long)pal1-3UL)",
        "contract": "Pinned flat32 pointer/address conversions are separately checked as complete RET identities. Cursor update is unsigned address subtraction, not C pointer arithmetic outside palette. The final before-base address value is never dereferenced by this loop. This does not justify an out-of-array typed dereference elsewhere or prove lookup indexes/links."
    },
    {
        "id": "getclosestcol-reverse-cursor",
        "file": "engine.c",
        "function": "getclosestcol",
        "before": "pal1-=3",
        "after": "pal1=(char *)((unsigned long)pal1-3UL)",
        "contract": "Pinned flat32 pointer/address conversions are separately checked as complete RET identities. Cursor update is unsigned address subtraction, not C pointer arithmetic outside palette. The final before-base address value is never dereferenced by this loop. This does not justify an out-of-array typed dereference elsewhere or prove lookup indexes/links."
    },
    {
        "id": "closest-color-row-5",
        "file": "engine.c",
        "function": "getclosestcol",
        "before": "\n\tj = (r>>3)*FASTPALGRIDSIZ*FASTPALGRIDSIZ+(g>>3)*FASTPALGRIDSIZ+(b>>3)+FASTPALGRIDSIZ*FASTPALGRIDSIZ+FASTPALGRIDSIZ+1;\n",
        "after": "\n\tj = (long)((unsigned long)(r>>3)*FASTPALGRIDSIZ*FASTPALGRIDSIZ+(unsigned long)(g>>3)*FASTPALGRIDSIZ+(unsigned long)(b>>3)+FASTPALGRIDSIZ*FASTPALGRIDSIZ+FASTPALGRIDSIZ+1UL);\n",
        "contract": "Unsigned32 products/sums/differences retain native low words before the pinned signed32 interpretation. This removes arithmetic overflow without proving the separate color/grid/link/table array bounds or initializer/caller ordering. No component clamp, graph cap or recovery path is introduced."
    },
    {
        "id": "closest-color-row-6",
        "file": "engine.c",
        "function": "getclosestcol",
        "before": "\n\tmindist++;\n",
        "after": "\n\tmindist = (long)((unsigned long)mindist+1UL);\n",
        "contract": "Unsigned32 products/sums/differences retain native low words before the pinned signed32 interpretation. This removes arithmetic overflow without proving the separate color/grid/link/table array bounds or initializer/caller ordering. No component clamp, graph cap or recovery path is introduced."
    },
    {
        "id": "closest-color-row-7",
        "file": "engine.c",
        "function": "getclosestcol",
        "before": "\n\tr = 64-r; g = 64-g; b = 64-b;\n",
        "after": "\n\tr = (long)(64UL-(unsigned long)r); g = (long)(64UL-(unsigned long)g); b = (long)(64UL-(unsigned long)b);\n",
        "contract": "Unsigned32 products/sums/differences retain native low words before the pinned signed32 interpretation. This removes arithmetic overflow without proving the separate color/grid/link/table array bounds or initializer/caller ordering. No component clamp, graph cap or recovery path is introduced."
    },
    {
        "id": "closest-color-row-8",
        "file": "engine.c",
        "function": "getclosestcol",
        "before": "\n\t\ti = colscan[k]+j; if ((colhere[i>>3]&pow2char[i&7]) == 0) continue;\n",
        "after": "\n\t\ti = (long)((unsigned long)colscan[k]+(unsigned long)j); if ((colhere[i>>3]&pow2char[i&7]) == 0) continue;\n",
        "contract": "Unsigned32 products/sums/differences retain native low words before the pinned signed32 interpretation. This removes arithmetic overflow without proving the separate color/grid/link/table array bounds or initializer/caller ordering. No component clamp, graph cap or recovery path is introduced."
    },
    {
        "id": "closest-color-row-9",
        "file": "engine.c",
        "function": "getclosestcol",
        "before": "\n\t\t\tpal1 = (char *)&palette[i*3];\n",
        "after": "\n\t\t\tpal1 = (char *)&palette[(long)((unsigned long)i*3UL)];\n",
        "contract": "Unsigned32 products/sums/differences retain native low words before the pinned signed32 interpretation. This removes arithmetic overflow without proving the separate color/grid/link/table array bounds or initializer/caller ordering. No component clamp, graph cap or recovery path is introduced."
    },
    {
        "id": "closest-color-row-10",
        "file": "engine.c",
        "function": "getclosestcol",
        "before": "\n\t\t\tdist = gdist[pal1[1]+g];\n",
        "after": "\n\t\t\tdist = gdist[(long)((unsigned long)pal1[1]+(unsigned long)g)];\n",
        "contract": "Unsigned32 products/sums/differences retain native low words before the pinned signed32 interpretation. This removes arithmetic overflow without proving the separate color/grid/link/table array bounds or initializer/caller ordering. No component clamp, graph cap or recovery path is introduced."
    },
    {
        "id": "closest-color-row-11",
        "file": "engine.c",
        "function": "getclosestcol",
        "before": "\n\t\t\t\tdist += rdist[pal1[0]+r];\n",
        "after": "\n\t\t\t\tdist = (long)((unsigned long)dist+(unsigned long)rdist[(long)((unsigned long)pal1[0]+(unsigned long)r)]);\n",
        "contract": "Unsigned32 products/sums/differences retain native low words before the pinned signed32 interpretation. This removes arithmetic overflow without proving the separate color/grid/link/table array bounds or initializer/caller ordering. No component clamp, graph cap or recovery path is introduced."
    },
    {
        "id": "closest-color-row-12",
        "file": "engine.c",
        "function": "getclosestcol",
        "before": "\n\t\t\t\t\tdist += bdist[pal1[2]+b];\n",
        "after": "\n\t\t\t\t\tdist = (long)((unsigned long)dist+(unsigned long)bdist[(long)((unsigned long)pal1[2]+(unsigned long)b)]);\n",
        "contract": "Unsigned32 products/sums/differences retain native low words before the pinned signed32 interpretation. This removes arithmetic overflow without proving the separate color/grid/link/table array bounds or initializer/caller ordering. No component clamp, graph cap or recovery path is introduced."
    },
    {
        "id": "closest-color-row-13",
        "file": "engine.c",
        "function": "getclosestcol",
        "before": "\n\t\tdist = gdist[pal1[1]+g]; if (dist >= mindist) continue;\n",
        "after": "\n\t\tdist = gdist[(long)((unsigned long)pal1[1]+(unsigned long)g)]; if (dist >= mindist) continue;\n",
        "contract": "Unsigned32 products/sums/differences retain native low words before the pinned signed32 interpretation. This removes arithmetic overflow without proving the separate color/grid/link/table array bounds or initializer/caller ordering. No component clamp, graph cap or recovery path is introduced."
    },
    {
        "id": "closest-color-row-14",
        "file": "engine.c",
        "function": "getclosestcol",
        "before": "\n\t\tdist += rdist[pal1[0]+r]; if (dist >= mindist) continue;\n",
        "after": "\n\t\tdist = (long)((unsigned long)dist+(unsigned long)rdist[(long)((unsigned long)pal1[0]+(unsigned long)r)]); if (dist >= mindist) continue;\n",
        "contract": "Unsigned32 products/sums/differences retain native low words before the pinned signed32 interpretation. This removes arithmetic overflow without proving the separate color/grid/link/table array bounds or initializer/caller ordering. No component clamp, graph cap or recovery path is introduced."
    },
    {
        "id": "closest-color-row-15",
        "file": "engine.c",
        "function": "getclosestcol",
        "before": "\n\t\tdist += bdist[pal1[2]+b]; if (dist >= mindist) continue;\n",
        "after": "\n\t\tdist = (long)((unsigned long)dist+(unsigned long)bdist[(long)((unsigned long)pal1[2]+(unsigned long)b)]); if (dist >= mindist) continue;\n",
        "contract": "Unsigned32 products/sums/differences retain native low words before the pinned signed32 interpretation. This removes arithmetic overflow without proving the separate color/grid/link/table array bounds or initializer/caller ordering. No component clamp, graph cap or recovery path is introduced."
    }
]
ASPECT_REWRITES = [
    {
        "id": "aspect-near-threshold",
        "file": "engine.c",
        "function": "dosetaspect",
        "before": "nytooclose = xdimen*2100;",
        "after": "nytooclose = (long)((unsigned long)xdimen*2100UL);",
        "contract": "SUPERBUILD is active in the pinned preprocessing configuration. Its near-threshold product wraps unsigned32 before signed32 interpretation. The constant far threshold and distrecip loop bounds fit signed32; no threshold clamp or inactive-branch claim."
    },
    {
        "id": "view-x-lower",
        "file": "engine.c",
        "function": "setview",
        "before": "wx1 = (x1<<12);",
        "after": "wx1 = (long)((unsigned long)x1<<12);",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "view-x-upper",
        "file": "engine.c",
        "function": "setview",
        "before": "wx2 = ((x2+1)<<12);",
        "after": "wx2 = (long)(((unsigned long)x2+1UL)<<12);",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "view-y-lower",
        "file": "engine.c",
        "function": "setview",
        "before": "wy1 = (y1<<12);",
        "after": "wy1 = (long)((unsigned long)y1<<12);",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "view-y-upper",
        "file": "engine.c",
        "function": "setview",
        "before": "wy2 = ((y2+1)<<12);",
        "after": "wy2 = (long)(((unsigned long)y2+1UL)<<12);",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "view-x-width",
        "file": "engine.c",
        "function": "setview",
        "before": "xdimen = (x2-x1)+1;",
        "after": "xdimen = (long)((unsigned long)x2-(unsigned long)x1+1UL);",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "view-y-height",
        "file": "engine.c",
        "function": "setview",
        "before": "ydimen = (y2-y1)+1;",
        "after": "ydimen = (long)((unsigned long)y2-(unsigned long)y1+1UL);",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "view-screen-products",
        "file": "engine.c",
        "function": "setview",
        "before": "divscale16(ydim*320L,xdim*200L)",
        "after": "divscale16((long)((unsigned long)ydim*320UL),(long)((unsigned long)xdim*200UL))",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "view-middle-counter",
        "file": "engine.c",
        "function": "setview",
        "before": "for(i=windowx1;i<=windowx2;i++)",
        "after": "for(i=windowx1;i<=windowx2;i=(long)((unsigned long)i+1UL))",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "view-column-limit",
        "file": "engine.c",
        "function": "setview",
        "before": "startdmost[i] = windowy2+1;",
        "after": "startdmost[i] = (long)((unsigned long)windowy2+1UL);",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "view-upper-start",
        "file": "engine.c",
        "function": "setview",
        "before": "for(i=windowx2+1;i<xdim;i++)",
        "after": "for(i=(long)((unsigned long)windowx2+1UL);i<xdim;i++)",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "view-offset",
        "file": "engine.c",
        "function": "setview",
        "before": "viewoffset = windowy1*bytesperline + windowx1;",
        "after": "viewoffset = (long)((unsigned long)windowy1*(unsigned long)bytesperline + (unsigned long)windowx1);",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "view-stereo-width",
        "file": "engine.c",
        "function": "setview",
        "before": "xdimen = (windowx2-windowx1+1)+(stereopixelwidth<<1);",
        "after": "xdimen = (long)((unsigned long)windowx2-(unsigned long)windowx1+1UL+((unsigned long)stereopixelwidth<<1));",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "view-stereo-ratio",
        "file": "engine.c",
        "function": "setview",
        "before": "divscale16(xdimen,windowx2-windowx1+1)",
        "after": "divscale16(xdimen,(long)((unsigned long)windowx2-(unsigned long)windowx1+1UL))",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "aspect-scale-product",
        "file": "engine.c",
        "function": "dosetaspect",
        "before": "j = xyaspect*320;",
        "after": "j = (long)((unsigned long)xyaspect*320UL);",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "aspect-center-index",
        "file": "engine.c",
        "function": "dosetaspect",
        "before": "horizlookup2[horizycent-1]",
        "after": "horizlookup2[(long)((unsigned long)horizycent-1UL)]",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "aspect-row-count",
        "file": "engine.c",
        "function": "dosetaspect",
        "before": "for(i=ydim*4-1;i>=0;i--)",
        "after": "for(i=(long)((unsigned long)ydim*4UL-1UL);i>=0;i--)",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "aspect-center-filter",
        "file": "engine.c",
        "function": "dosetaspect",
        "before": "if (i != (horizycent-1))",
        "after": "if (i != (long)((unsigned long)horizycent-1UL))",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "aspect-row-denominator",
        "file": "engine.c",
        "function": "dosetaspect",
        "before": "divscale28(1,i-(horizycent-1))",
        "after": "divscale28(1,(long)((unsigned long)i-((unsigned long)horizycent-1UL)))",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "aspect-range-product",
        "file": "engine.c",
        "function": "dosetaspect",
        "before": "mulscale32(viewingrange*320,xdimenrecip)",
        "after": "mulscale32((long)((unsigned long)viewingrange*320UL),xdimenrecip)",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "aspect-angle-start",
        "file": "engine.c",
        "function": "dosetaspect",
        "before": "x = (640<<16)-mulscale1(xinc,xdimen);",
        "after": "x = (long)((640UL<<16)-(unsigned long)mulscale1(xinc,xdimen));",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    },
    {
        "id": "aspect-angle-accumulator",
        "file": "engine.c",
        "function": "dosetaspect",
        "before": "x += xinc;",
        "after": "x = (long)((unsigned long)x+(unsigned long)xinc);",
        "contract": "Unsigned32 products, sums, differences and left shifts preserve native low words before the pinned signed32 interpretation. Native signed comparisons and SAR remain unchanged. Existing auxiliary division faults are retained; this expression rewrite does not prove screen/table indexes, extents, ES/DF, caller setup, public return use or global initialization. No dimension clamp, denominator guard or narrowed returning path."
    }
]
REWRITES = (GETANGLE_NEGATION, INSIDE_DETERMINANT) + tuple(GEOMETRY_REWRITES) + tuple(INTERSECTION_REWRITES) + tuple(CLIPPING_REWRITES) + tuple(RAY_REWRITES) + tuple(VISIBILITY_REWRITES) + tuple(MISC_REWRITES) + tuple(COLOR_REWRITES) + tuple(ASPECT_REWRITES)

WORD_MODEL_SOURCE = b"""/* Research-only pinned DOS representation check; never inserted in ENGINE.C. */
typedef char WordModelCheck[(sizeof(long)==4 && sizeof(unsigned long)==4 && sizeof(int)==4 && sizeof(short)==2 && ~0L==-1L && (long)0xffffffffUL==-1L && (long)0x80000000UL==(-2147483647L-1L))?1:-1];
long epb_word_model(unsigned long word) { return (long)word; }
"""


POINTER_MODEL_SOURCE = b"""/* Pinned flat32 representation, not a bounds/effective-type exemption. */
typedef char PointerModelCheck[(sizeof(void *)==4 && sizeof(unsigned long)==4 && sizeof(char)==1 && (char)255>0)?1:-1];
void *epb_pointer_model(unsigned long word) { return (void *)word; }
"""
ADDRESS_MODEL_SOURCE = b"""/* Pinned flat32 inverse conversion; no memory is dereferenced. */
typedef char AddressModelCheck[(sizeof(void *)==4 && sizeof(unsigned long)==4)?1:-1];
unsigned long epb_address_model(const void *pointer) { return (unsigned long)pointer; }
"""


def apply(data):
    """Require each reviewed site exactly once in its pinned function scope."""
    applied = []
    for row in REWRITES:
        name = row['function'].encode('ascii')
        pattern = rb'(?m)^' + re.escape(name) + rb'[ \t]*\([^;{}]*?\)[ \t]*\n\{'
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
