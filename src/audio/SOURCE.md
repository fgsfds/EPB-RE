# AudioLib source attribution

`mpu401.c` is adapted from James R. Dose / Apogee Software's MPU-401 driver, distributed as part of Duke Nukem 3D's AudioLib under GPL version 2 or later. Original notices remain in the source; [COPYING](COPYING) contains the supplied GPL version 2 text.

Pinned source: [MPU401.C](https://github.com/videogamepreservation/dukenukem3d/blob/ef609159bd352985a0c63734a11241d86c873fe5/audiolib/SOURCE/MPU401.C), commit `ef609159bd352985a0c63734a11241d86c873fe5`, Git blob `e812b70e3c46c14e540fc2872c70ac294c0b3da8`. The recovered original bytes independently reproduce that Git blob hash; the original is retained under ignored `work/omf-mpu/upstream/`.

The EPB adaptation supplies the exact compiler intrinsic declarations instead of redistributing compiler headers, uses unsigned port arithmetic to define wrap for all addresses, and spells out the existing memory-unlock rollback calls. It adds target-width checks and strict original CONST/DATA identity registration. There are no authored assembly instructions. Complete code, data, entry and relocation acceptance is documented in [the OMF restoration audit](../../docs/OMF-C-RESTORATION.md).

The GUS wrappers `gusuart.c`, `gusdma.c`, `gustimer.c` and `gusirq.c` are reconstructed directly from the pinned EPB object modules, with original runtime helpers retained. They do not import a Duke implementation. Their complete section, ABI, packed-state and implicit flag contracts are recorded in the same restoration audit.

`ultracfg.c` likewise reconstructs the complete native `gf1utils.c` parser directly from pinned EPB OMF bytes. Its environment string, relocated pointer and cursor remain original objects; no upstream implementation is imported.

`gusmixer.c` reconstructs the six complete native mixer controls from pinned EPB `gf1mixer.c` OMF. It retains the original shared mask, control-port object and port-output helper.

`dpmi.c` is adapted from James R. Dose / Apogee's [DPMI.C](https://github.com/videogamepreservation/dukenukem3d/blob/ef609159bd352985a0c63734a11241d86c873fe5/audiolib/SOURCE/DPMI.C), the same pinned Duke commit, Git blob `ea87f517bf4aca3c9d16642b680649e72de73d2a`. The recovered 5,580-byte original independently reproduces that blob. Original notices and GPL terms remain in the modified source; the supplied [COPYING](COPYING) applies. The dated adaptation retains original register storage, supplies audited compiler/interrupt declarations and uses unsigned region-address subtraction. One explicitly authored selector store is retained for exact encoding and counted as seven assembly bytes. No DOS-memory allocation pragmas from DPMI.H are imported.

The register union and segment-record declarations now live in [`dosregs.h`](../runtime/dosregs.h), shared by `dpmi.c` and the reconstructed CRT `int386`/`int386x` wrappers. The header retains the Apogee/Dose attribution, GPL terms and reference to the supplied license. Additional target-width and signed-word checks qualify the same native layout. Moving the declarations leaves DPMI's complete 410-byte CODE, seven authored selector-store bytes and 33 LE sites unchanged; its source/header audit pins are refreshed. The two CRT wrapper implementations are reconstructed directly from EPB's pinned Watcom objects, rather than copied from Duke's DPMI implementation.

`useropts.c` adapts the GPL AudioLib `USER.C` reconstruction at Duke revision `69037cb710a2017f55da983754fc72e225789cc0`, `src/audio/user.c`, originally sourced from gamesrc-ver-recreation/audiolib `c363124d376d373441a21b3304eb44d32c0a69f7`. Original notices remain; the adaptation supplies compiler declarations and instruction-free register identities. Its source records the CRT vector/sentinel contract.
