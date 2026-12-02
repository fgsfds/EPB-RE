"""Qualified compiler-intrinsic substitutions for the pinned Build engine.

// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release.

Research only; caller expressions and the rest of the engine remain unreviewed.
"""

REWRITES = [
    {
        "id": "koutpw-remove-authored-body",
        "file": "pragmas.h",
        "before": "#pragma aux koutpw =\\\n\t\"out dx, ax\",\\\n\tparm [edx][eax]\\\n\tmodify exact \\\n\n",
        "after": "#pragma aux koutpw parm [edx][eax] modify exact [];\n\n",
        "contract": "Retain the unused ABI declaration, with no authored instructions and no fake empty implementation. All calls are routed through the compiler intrinsic by the following macro."
    },
    {
        "id": "koutpw-route-to-compiler",
        "file": "pragmas.h",
        "before": "#pragma aux mul3 =",
        "after": "#pragma intrinsic(outpw)\n#define koutpw(p,v) outpw((unsigned)(p),(unsigned)(v))\n\n#pragma aux mul3 =",
        "contract": "Each argument evaluates once. Unsigned conversion preserves native low 16-bit port/value words. The pinned conio outpw intrinsic emits OUT DX,AX; returned values are discarded at all 15 current call sites. Caller arithmetic and geometry/initialization domains remain separate review requirements."
    }
]


def apply(data):
    applied = []
    for row in REWRITES:
        old, new = row['before'].encode('ascii'), row['after'].encode('ascii')
        if data.count(old) != 1:
            raise ValueError('Expected exactly one original intrinsic site: ' + row['id'])
        data = data.replace(old, new)
        applied.append(dict(row))
    return data, applied
