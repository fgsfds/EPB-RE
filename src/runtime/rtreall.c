/* Complete native near realloc CODE, reconstructed from pinned EPB OMF.
 * Both native aliases (_nrealloc_ and realloc_) enter at offset zero.
 * Valid non-NULL inputs are live allocations from this native near heap.
 * _nmsize reads (block_size & ~1)-4. A valid block has aligned size B>=12;
 * for request<=B-4, max((request+7)&~3,12)<=B without unsigned overflow.
 * __HeapManager_expand then takes its shrink/same-size success path and
 * _nexpand returns the original pointer. Thus a failed first expand implies
 * request>oldsize, and a successful _nmalloc has room for the entire copy.
 * New live allocations are disjoint; the failed DPMI path retains the old
 * mapping. memcpy reads exactly oldsize before the old allocation is freed.
 * Failed new allocation restores the old extent through _nexpand(old,oldsize).
 *
 * The actual _nmalloc/_nfree/_nmsize preserve every GP register except EAX;
 * _nexpand and __ReAllocDPMIBlock also change EDX, preserving EBX/ECX/ESI/EDI/
 * EBP. Their real callbacks/interrupt continuations remain external calls.
 * The initialized union starts with the failed expand's full zero result,
 * then replaces AL with the extender byte; it reads no unknown high bits.
 * Header offset and size adjustments use native unsigned modulo32 arithmetic
 * at the DPMI boundary, without C pointer arithmetic or added input guards.
 * eax_pointer consumes and returns the actual header address; it is an empty
 * register contract, not authored assembly. The compiler emits memcpy and
 * every other instruction; no raw instruction bytes or output patches.
 */
typedef unsigned U;
typedef unsigned char B;
typedef char Widths[sizeof(U)==4 && sizeof(void*)==4 && (B)256==0 ? 1 : -1];
typedef union {U word;B byte[4];} Word;
extern B _Extender;
extern void *_nmalloc(U),*_nexpand(void *,U),*__ReAllocDPMIBlock(void *,U);
extern void _nfree(void *);
extern U _nmsize(void *);
#pragma aux _nmalloc modify exact [eax];
#pragma aux _nfree modify exact [eax];
#pragma aux _nmsize modify exact [eax];
#pragma aux _nexpand modify exact [eax edx];
#pragma aux __ReAllocDPMIBlock modify exact [eax edx];
extern void *eax_pointer(void *);
#pragma aux eax_pointer = parm nomemory [eax] value [eax] modify exact nomemory [];
extern void *memcpy(void *,const void *,U);
#pragma intrinsic(memcpy);
void *_nrealloc(void *old,U size){
 void *result;U oldsize;Word ext;
 if(!old)return _nmalloc(size);
 if(!size){_nfree(old);return 0;}
 oldsize=_nmsize(old);result=_nexpand(old,size);
 if(!result){
  ext.word=(U)result;ext.byte[0]=_Extender;
  if(ext.word==1){void *header=eax_pointer((void *)((U)old-4));result=__ReAllocDPMIBlock(header,size+4);if(result)return (void *)((U)result+4);}
  result=_nmalloc(size);
  if(result){memcpy(result,old,oldsize);_nfree(old);}
  else _nexpand(old,oldsize);
 }
 return result;
}
