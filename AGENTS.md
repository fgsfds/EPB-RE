# EPB-RE agent instructions

- Keep instructions, restoration notes and reports in English.
- Work on the requested restoration branch (`c-restoration` for this setup).
- Use fgsfds <4870330+fgsfds@users.noreply.github.com> and sign commits with key `141D19E46490A9B1`, following the user's repository policy. Do not inherit Fate-RE's unsigned-commit exception. Publish only when authorized.
- For exact C restoration, read [epb-exact-restoration](.agents/skills/epb-exact-restoration/SKILL.md) once per task and follow relevant references as needed.
- Keep triage, ready probes, deterministic checks, CI observation and small documentation edits with the integrator. Delegate only an independent compiler hypothesis or meaningful C/ABI/verifier question; see [routing](docs/RESTORATION-AGENTS.md) and the selected TOML profile.
- Keep probes under ignored `work/` directories. Assign disjoint scratch and routines when delegating. The integrator owns production edits, acceptance, inventories, metrics and publication.
- Prefer ordinary compiler-generated C over handwritten inline assembly. Use defined integer, pointer and ABI semantics.
- C replacements must enter the existing production build and preserve both pinned `GAME.EXE` releases byte for byte, including LE relocation sites, classes, targets and ordering. Do not create a separate C-only production executable or change expected hashes to accept a mismatch.
- The Watcom 10.5 compiler is a pinned research tool, not proof of the original compiler for all EPB game objects. Preserve the documented provenance and unknowns in [reconstruction](docs/reconstruction.md).
- Run `python tools/restore.py validate --build work/restoration-build` for acceptance. It rebuilds current production sources and verifies both executables. Hashing old output alone is insufficient. Use `--full` for tooling changes and periodic regression checkpoints.
- Use `context` and `probe` for bounded evidence. Focused probe success is not whole-image acceptance. See [workflow](docs/RESTORATION-WORKFLOW.md) for the current section-level registration format and limits.
- Keep one concise unresolved blocker entry in `docs/C-RESTORATION-ATTEMPTS.md` when evidence changes the next probe: flags, first meaningful mismatch, next hypothesis. Remove resolved entries; keep full logs in ignored scratch.
- Keep commits focused and include verification results. Update `docs/C-RESTORATION-PROGRESS.md` when measured coverage changes. Separate newly restored C, historical binary objects, standalone assembly, inline assembly and table data; do not infer C coverage from object provenance.
- Keep reusable skills under `.agents/skills/`. Use `epb-restoration-coordination` for delegation and `epb-compiler-research` for novel compiler/ABI hypotheses. Default to 0-2 useful children within host limits, with bounded fresh context and profile settings; no worker quota.
- Serialize compiler sessions; run DOSBox windowlessly using DOSBox Staging and skip game smoke. Configuration work or bounded trials do not resume a paused open-ended restoration goal.
- After an authorized push, observe CI for its exact SHA through paginated push-run/job APIs. Pending or absent required checks are unverified. Report additional failures and resolve unknown required/optional policy before claiming overall success.

## Historical source references

Consult [source references](docs/BUILD-SOURCE-REFERENCES.md) for Build Engine algorithms, types and compiler idioms. Similarity never replaces exact binary and relocation verification; preserve attribution and licenses.
