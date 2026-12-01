# C restoration progress

Observed 2026-12-01T12:15:03+00:00. Twenty-four compiler units restore 28 complete routine bodies in each image. This batch adds the 59-byte exit dispatcher and both sprite classifiers (440-byte pointer form, 419-byte scalar-picture form) to both releases. Restored instruction bytes total 1,658 retail and 1,628 update; none contain handwritten inline instructions.

| Release | Remaining source assembly | Restored C | Assembly / source-owned instructions | Known assembly / code plus opaque | Opaque historical CODE |
| --- | ---: | ---: | ---: | ---: | ---: |
| retail-1.0 | 317,701 bytes | 1658 bytes | 99.480835% | 49.052761% | 50.691245% |
| update | 306,824 bytes | 1628 bytes | 99.472203% | 48.182615% | 51.561730% |

Inline assembly is included conservatively: C sections with inline instructions in source or transitive headers are charged entirely as assembly risk until audited ranges exist. Numeric-byte pragmas are detected. Register-only ABI declarations emit no handwritten instructions. Historical CODE/startup objects remain opaque and receive no restored-C credit. Embedded data/table directives are excluded from instruction totals; the DOS stub is outside the LE audit. All 21 bytes between/after the newly restored classifiers remain assembly. Unqualified scan/player-sound candidates remain scratch-only and receive no credit.

Reproduce attribution with `python tools/restoration_coverage.py` after current passing validation. Each new unit passed complete code and relocation probes for both releases: 59 bytes/three LE sites, 440 bytes/one LE site and 419 bytes/one LE site. Both production executables passed pinned whole-file sizes and SHA-256 values, including LE serialization. Source-only exact acceptance was used; unchanged tooling previously passed 13 regression tests. The byte-return AL interface of the pointer classifier and full EAX return of the scalar classifier are preserved.

The [timestamped history](C-RESTORATION-HISTORY.json) records observed completions and input-snapshot hashes. The latest interval added 1836 C bytes across both releases in 1874 seconds. The rolling estimate uses three completed intervals: 2492 bytes in 3395 seconds. Linear extrapolation gives approximately **20 days of continuous work** for remaining known assembly plus opaque CODE, compared with the preceding 29-day estimate. Larger routines and compiler blockers can change throughput sharply, and some hardware/ABI instructions may be irreducible. This is a highly uncertain projection, not a promised completion date.

The preceding publication passed [GitHub build verification](https://github.com/fgsfds/EPB-RE/actions/runs/46639856310) for `ea835417e19969e8d9639b6cbe62054ae8d634af`. Each new push requires observation of its own exact SHA.
