//-------------------------------------------------------------------------
/*
Copyright (C) 1996, 2003 - 3D Realms Entertainment

This file is NOT part of Duke Nukem 3D version 1.5 - Atomic Edition
However, it is either an older version of a file that is, or is
some test code written during the development of Duke Nukem 3D.
This file is provided purely for educational interest.

Duke Nukem 3D is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms
*/
//-------------------------------------------------------------------------

/* EPB adaptation of the readable MACT counterpart in abedegno/duke3d-1.3d,
 * revision69037cb710a2017f55da983754fc72e225789cc0,
 * src/mact/vector/vector-counterpart.c.txt. This is a modern reconstruction,
 * not recovered historical VECTOR.C. GPL text: ../audio/COPYING.
 *
 * Vector objects contain three binary64 components,24 bytes total. Scalar
 * outputs name writable doubles. Inputs/outputs may alias: each component
 * store precedes the later native loads, including in CrossProduct. Rotation
 * first builds its four real vector temporaries, then copies the24-byte result.
 * No enlarged objects, alias restrictions, finite-only domain or zero-length
 * guard is introduced. The native x87 operand/store order, signed zero, NaN,
 * divide-by-zero and returning/faulting continuations remain unchanged.
 *
 * The compiler inlines determinant/scale/length expressions; no handwritten
 * instructions are present. sqrt is the compiler math intrinsic. Each native
 * discarded errno expression still calls the actual EAX-only scratch-address
 * accessor, whose bound4-byte int object is supplied by runtime/scratch.c.
 * Normalize/Decompose keep their actual length and reciprocal temporaries.
 * The grouped rotation object exposes their native contiguous stack layout.
 * Scalar double arguments retain native callee cleanup (8/32/16 bytes for
 * ScaleVector/2x2Det/RotateVAV); RotateVAV uses the real ESI structure-result
 * pointer and returns its address in EAX. Other floating results use ST(0).
 */
typedef double appfloat;
typedef struct {appfloat x,y,z;} fpvector_t;
typedef char VectorWidths[sizeof(appfloat)==8 && sizeof(fpvector_t)==24 && sizeof(int)==4 && sizeof(void*)==4?1:-1];
extern double sqrt(double);
#pragma intrinsic(sqrt)
extern int *__get_errno_ptr(void);
#pragma aux __get_errno_ptr modify exact [eax];
#define errno (*__get_errno_ptr())
#define FP_DotProduct(a,b) ((a)->x*(b)->x+(a)->y*(b)->y+(a)->z*(b)->z)
#define ASSIGN_VECTOR(v,a,b,c) {(v).x=(a);(v).y=(b);(v).z=(c);}
void FP_VectorAdd(fpvector_t *result, fpvector_t *v1, fpvector_t *v2)
{
    result->x = v1->x + v2->x;
    result->y = v1->y + v2->y;
    result->z = v1->z + v2->z;
}
void FP_VectorSub(fpvector_t *result, fpvector_t *v1, fpvector_t *v2)
{
    result->x = v1->x - v2->x;
    result->y = v1->y - v2->y;
    result->z = v1->z - v2->z;
}
void FP_ScaleVector(fpvector_t *result, fpvector_t *v, appfloat scale)
{
    result->x = v->x * scale;
    result->y = v->y * scale;
    result->z = v->z * scale;
}
appfloat FP_VectorLength(fpvector_t *v)
{
    appfloat length;
    length = sqrt(FP_DotProduct(v,v));
    errno;
    return length;
}
void FP_NormalizeVector(fpvector_t *v){
 appfloat length=sqrt(FP_DotProduct(v,v)),scale;errno;scale=1.0/length;
 v->x*=scale;v->y*=scale;v->z*=scale;
}
appfloat FP_2x2Det(appfloat x1, appfloat y1, appfloat x2, appfloat y2)
{
    return x1*y2 - x2*y1;
}
void FP_CrossProduct(fpvector_t *result, fpvector_t *v1, fpvector_t *v2)
{
    result->x = FP_2x2Det(v1->y,v1->z,v2->y,v2->z);
    result->y = -FP_2x2Det(v1->x,v1->z,v2->x,v2->z);
    result->z = FP_2x2Det(v1->x,v1->y,v2->x,v2->y);
}
appfloat FP_TripleProduct(fpvector_t *vec1, fpvector_t *vec2, fpvector_t *vec3)
{
    fpvector_t cross;
    FP_CrossProduct(&cross,vec2,vec3);
    return FP_DotProduct(vec1,&cross);
}
void FP_DecomposeVector(fpvector_t *vector,fpvector_t *unit,appfloat *length){
 appfloat n=sqrt(FP_DotProduct(vector,vector)),scale;errno;*length=n;scale=1.0/(*length);
 unit->x=vector->x*scale;unit->y=vector->y*scale;unit->z=vector->z*scale;
}
fpvector_t FP_RotateVAV(fpvector_t *vector,fpvector_t *rotvector,appfloat cosang,appfloat sinang){
 struct {fpvector_t cross,result,axis,scaled;} terms;appfloat scale;
 terms.scaled.x=vector->x*cosang;terms.scaled.y=vector->y*cosang;terms.scaled.z=vector->z*cosang;
 FP_CrossProduct(&terms.cross,rotvector,vector);
 terms.cross.x*=sinang;terms.cross.y*=sinang;terms.cross.z*=sinang;
 scale=FP_DotProduct(rotvector,vector)*(1.0-cosang);
 terms.axis.x=rotvector->x*scale;terms.axis.y=rotvector->y*scale;terms.axis.z=rotvector->z*scale;
 ASSIGN_VECTOR(terms.result,terms.scaled.x+terms.cross.x+terms.axis.x,terms.scaled.y+terms.cross.y+terms.axis.y,terms.scaled.z+terms.cross.z+terms.axis.z);
 return terms.result;
}
