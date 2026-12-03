# Shared source references

Use historical source for algorithms/types/compiler idioms, then verify EPB's complete bytes and relocations. Preserve donor notices and licenses. Source similarity alone grants no C credit.

## Build engine

[Redneck-Rampage-RE](https://github.com/NBlood/Redneck-Rampage-RE/tree/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/enginerr), revision `4109fb04260eaaddf9ccfcd5ef42bcd355b5f353`, is the main lead. Its published ENGINE.OBJ and EPB's `engine.c-2d2fe0814835.obj` share the complete 119,771-byte CODE, SHA-256 `ee5a1046f35c42d7982a2662f8f0d37de043960005ede39acf9280495acc638b`; whole objects differ. The donor makefile specifies `/4r /s /or`.

The accompanying source reproduces all five sections, 473 global/private definitions, 480 externals, 6,367 fixups, owned storage and both linked placements (5,788 LE sites each). The latest research profile has **148 scoped rewrites in 22 functions**, plus 15 compiler word-output sites. It remains **unregistered, with zero production C credit**. Arithmetic, memory, callers/initialization, public returns and complete emitted-assembly inventory are still integration gates.

The qualifier pins six upstream files via `SOURCE_BLOBS` in [qualify_shared_engine.py](../tools/qualify_shared_engine.py), retains untouched seeds and verifies every adapted source/header/tool input. Use original Watcom headers, supplied separately. A connector can transcode Latin-1 comments to UTF-8: reverse that only if the recovered original bytes reproduce the pinned Git blob SHA-1.

```text
python tools/qualify_shared_engine.py --sources work/shared-engine/upstream --headers <Watcom-10.5-H-directory> --defined-arithmetic --word-output-intrinsic --line-info --preprocess
python tools/audit_shared_engine.py --preprocessed <build>/engpp.obj --input-manifest <build>/inputs.json --line-object <build>/engine.obj --output <scratch-inventory.json>
python tools/review_engine_lookups.py --build <build> --output <scratch-lookup-review.json>
python tools/probe_visibility_capacity.py --dependencies work/analysis-deps --output <scratch-capacity.json>
```

Latest local profile: `work/shared-engine/compile-20261202T230654222520Z`. Scratch may be absent in another checkout; regenerate it. pycparser 3.12 and Unicorn 2.1.4 are optional research dependencies, not production dependencies. Never compile the parser's syntax-adapted analysis view. `/d1` line candidates are not authored boundaries; missing records/calls do not prove non-emission. `/d1+` changes CODE and is stopped.

| Evidence | Keep/use |
| --- | --- |
| [Review](SHARED-ENGINE-REVIEW.json) | Current profile, qualification, remaining gates and regeneration references. |
| [Sites](SHARED-ENGINE-SITES.json) | 53 manually identified spans /652 authored bytes in 14 functions; five additional zero-authored bodies. Still partial. |
| [Intrinsics](SHARED-ENGINE-INTRINSICS.json) | Fifteen `outpw` sites; 30 candidate authored bytes removed per release, no production credit. |
| [Lookups](SHARED-ENGINE-LOOKUPS.json) | All 4,096 root inputs, 4,352 initialized shifts and all 2^32 downstream lookup words locally bounded. API ordering remains open. |
| [Capacity](SHARED-ENGINE-CAPACITY.json) | Native cansee returns success for 513 sectors after index512 overwrites colnext[0] low16. Preserve this continuation; do not cap or enlarge the worklist. |
| [Colors](SHARED-ENGINE-COLORS.json) | Conditional 6-bit palette/query and unchanged-graph proof. The capacity witness can invalidate that graph condition. |

Integer/address conversion modules establish the pinned flat32 representation only, not bounds/effective-type exemptions. Preserve native IDIV faults, INT_MIN absolute-value behavior, possible nontermination and ordered aliases. See [stopped engine probes](C-RESTORATION-ATTEMPTS.md#engine).

## Duke and AudioLib

- Additional MACT aids at Duke revision `69037cb710a2017f55da983754fc72e225789cc0`: [utilities](https://github.com/abedegno/duke3d-1.3d/blob/69037cb710a2017f55da983754fc72e225789cc0/src/mact/util_lib.c) and [Pentium timing](https://github.com/abedegno/duke3d-1.3d/blob/69037cb710a2017f55da983754fc72e225789cc0/src/mact/penttime/penttime.c). The [EPB utility](../src/game/mactutil.c), [fixed-math](../src/math/mactmath.c), [Pentium timing](../src/game/penttime.c) and [keyboard](../src/game/keyboard.c) adaptations are accepted. See [attempts](C-RESTORATION-ATTEMPTS.md) for remaining gates.
- [MACT vector counterpart](https://github.com/abedegno/duke3d-1.3d/blob/69037cb710a2017f55da983754fc72e225789cc0/src/mact/vector/vector-counterpart.c.txt), Git blob `3ee0423da1c94ebeedbeba8e3d0cd6ddeb223b2f`: modern GPL reconstruction, not historical VECTOR.C. Its documented optimization profile enabled ordinary C inlining for EPB; the accepted adaptation and ABI contracts are in [vector.c](../src/math/vector.c).
- [vanilla_duke3D](https://github.com/fabiensanglard/vanilla_duke3D/tree/05ba48edb2da5b3256736039b03a853e1ea0ceef), revision `05ba48edb2da5b3256736039b03a853e1ea0ceef`: eight compared Build bodies (including getangle, inside, updatesector, slope queries and sprite insertion/deletion) match Redneck after comment/whitespace removal. No EPB whole-file equivalence is implied.
- [Preserved Duke source](https://github.com/videogamepreservation/dukenukem3d/tree/ef609159bd352985a0c63734a11241d86c873fe5), revision `ef609159bd352985a0c63734a11241d86c873fe5`: MPU401.C and DPMI.C informed accepted modules. Exact donor identities, notices and GPL attribution live in [src/audio/SOURCE.md](../src/audio/SOURCE.md).
- Same Duke revision, `audiolib/SOURCE/DMA.C` and DMA.H: blobs `6a05872c30f98f8dcca61d9eb3b8f0dd547b268a` / `f68d4ea2e5818f420e631ac60c76691479cd4118`. Port table matches; complete setup/count scheduling still fails. Keep donor licenses on any import.
- Same revision, `source/GAME.C` coords: blob `154460e100c45c464a88ba229bd80a1261070783`. Eleven rows, x=250 and multiplayer guard match EPB better than Redneck's seven-row version. `AM` means ammo_amount[GROW_WEAPON=11] in the donor, not aim_mode. Donor player stride911 differs from EPB1014; never import that layout wholesale. Short-color prototype trial emits777 versus713; current EPB caller ABI remains authoritative.
- AWE32.C is only a lead: donor comments out InitMPU and initializes lBankSizes with0; EPB has the entry and starts with4050. Audit segment context and find the correct revision first.

Other starting points: [Blood-RE](https://github.com/NBlood/Blood-RE) and [commercial Duke sources](https://github.com/commercial-game-sources/duke_nukem_3d). They are references, not build dependencies. No unverified revision is treated as an EPB match.
