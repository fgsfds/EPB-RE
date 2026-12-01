# Historical Build Engine references

Inherited research starting points from Fate-RE:

- https://github.com/fabiensanglard/vanilla_duke3D
- https://github.com/NBlood/Redneck-Rampage-RE/
- https://github.com/videogamepreservation/dukenukem3d
- https://github.com/commercial-game-sources/duke_nukem_3d
- https://github.com/NBlood/Blood-RE

Use these for historical algorithms, types and compiler idioms. Preserve attribution and applicable licenses. These are research references, not pinned build dependencies or a claim that each source matches EPB. Record the exact revision and relevant findings when used. Consult EPB's existing `reconstruction.md` and OMF layout provenance before repeating object research. Exact bytes and LE relocations in both pinned EPB executables remain authoritative.

## Direct shared-source check (2026-12-01)

Checked the original Duke/Build tree at [`fabiensanglard/vanilla_duke3D` revision `05ba48edb2da5b3256736039b03a853e1ea0ceef`](https://github.com/fabiensanglard/vanilla_duke3D/tree/05ba48edb2da5b3256736039b03a853e1ea0ceef) and [`NBlood/Redneck-Rampage-RE` revision `4109fb04260eaaddf9ccfcd5ef42bcd355b5f353`](https://github.com/NBlood/Redneck-Rampage-RE/tree/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353).

The C bodies of `printext256`, `getangle`, `inside`, `updatesector`, `getceilzofslope`, `getflorzofslope`, `insertsprite` and `deletesprite` are identical between [Duke's `SRC/ENGINE.C`](https://github.com/fabiensanglard/vanilla_duke3D/blob/05ba48edb2da5b3256736039b03a853e1ea0ceef/SRC/ENGINE.C) and [Redneck's `enginerr/ENGINE.C`](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/enginerr/ENGINE.C), after removing comments/whitespace. This is a source comparison, not a claim that either whole source file is identical to EPB's game code. The shared `printext256` signature also confirms short color fields and a byte font-size field; the EPB caller adapter uses the observed promoted register words.

A direct binary-section check provides a stronger engine lead:

| Input | Whole-file identity/size |
| --- | --- |
| EPB pinned `engine.c-2d2fe0814835.obj` | SHA-256 `2d2fe08148359770d6f839cfd7919dacfdc83957c5947efb26eca2110b9afee4`; 197,106 bytes |
| Published [Redneck `enginerr/ENGINE.OBJ`](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/enginerr/ENGINE.OBJ) | Git blob SHA-1 `c8cfc86396b2b3360e1db1c4322b3df4c27e0491`; 197,095 bytes |

Both have a 119,771-byte `_TEXT`/`CODE` section with SHA-256 `ee5a1046f35c42d7982a2662f8f0d37de043960005ede39acf9280495acc638b`. The published object was read through the GitHub connector as base64 and independently decoded as checksum-checked OMF SEGDEF/LEDATA records; the local object used `tools/omf_sections.py`. Object-wide identity does not match. External symbols, relocation tuples, data sections and compilation from the accompanying source remain separate checks; this result does not establish their equality or replace the EPB oracle.

Redneck's pinned [`enginerr/MAKEFILE`](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/enginerr/MAKEFILE) specifies `wcc386 engine /4r /s /or`. It is a concrete starting point for compiling the shared engine rather than translating each engine routine from scratch. Compiler identity, headers, inline pragmas and all EPB relocation bindings still need qualification. Preserve Ken Silverman's attribution and the accompanying [Build license](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/enginerr/BUILDLIC.TXT) when source is brought into the checkout. No C restoration credit is assigned merely for this source or object match.
