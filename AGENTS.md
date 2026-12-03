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
- Follow the [documentation policy](#documentation-policy) when recording restoration evidence and progress.
- Keep commits focused and include verification results.
- Keep reusable skills under `.agents/skills/`. Use `epb-restoration-coordination` for delegation and `epb-compiler-research` for novel compiler/ABI hypotheses. Default to 0-2 useful children within host limits, with bounded fresh context and profile settings; no worker quota.
- Serialize compiler sessions; run DOSBox windowlessly using DOSBox Staging and skip game smoke. Configuration work or bounded trials do not resume a paused open-ended restoration goal.
- After an authorized push, observe CI for its exact SHA through paginated push-run/job APIs. Pending or absent required checks are unverified. Report additional failures and resolve unknown required/optional policy before claiming overall success.

## Documentation policy

- Keep only facts useful for the next restoration decision, reproducing a result, or understanding a correctness contract. If an addition changes none of these, omit it. Remove obsolete claims when replacing them; do not retain task narration, generic advice or exhaustive inventories.
- Give each fact one home: module contracts beside source, identities/flags/ranges in the registry, process in the workflow. Link instead of copying code, tables or evidence between documents.
- Update `docs/C-RESTORATION-PROGRESS.md` in place as one current snapshot when measured coverage changes. Distinguish C, standalone/inline assembly, opaque code and data; object provenance is not C credit. Do not append batch diaries, repeated test/CI reports, weekly usage or old estimates.
- Keep one unresolved entry per target in `docs/C-RESTORATION-ATTEMPTS.md`, normally 2-4 sentences: relevant flags, best baseline path, meaningful mismatch and next hypothesis. Summarize findings rather than every variant; remove resolved blockers and success narratives. Label unverified ideas as hypotheses and state the evidence needed to resolve them.
- Put full logs, generated AST inventories, disassembly and header-hash lists in ignored `work/`. Keep committed evidence compact while preserving necessary manual ABI/bounds/site/relocation proofs, pins and reproduction references.
- Keep timing history to timestamps, C totals and pauses, with current metrics stored once. Do not repeat target tables or checkpoint prose in every sample.
- A completed checkpoint alone does not warrant a documentation update. Record a failed attempt only when it rules out an approach or gives a concrete next research step; omit trial narration and unchanged findings.
- Before committing, trim the documentation diff: replace existing notes rather than appending parallel reports, and ensure each addition supports future work and cannot be shortened without losing actionable evidence. Do not create another document for information an existing one already owns.

## Historical source references

Consult [source references](docs/BUILD-SOURCE-REFERENCES.md) for Build Engine algorithms, types and compiler idioms. Similarity never replaces exact binary and relocation verification; preserve attribution and licenses.
