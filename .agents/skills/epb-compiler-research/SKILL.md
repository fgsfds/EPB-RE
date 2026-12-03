---
name: epb-compiler-research
description: Investigate one bounded EPB compiler or ABI mismatch with defined C semantics and complete per-version byte and LE relocation evidence.
---

Supplement `epb-exact-restoration`; follow `docs/RESTORATION-WORKFLOW.md` and `docs/RESTORATION-AGENTS.md`.

- Confirm active scope, disjoint ownership, absolute cwd/runtime, frozen inputs, scratch and a variant budget. Loading a skill does not resume paused work.
- Start with `python tools/restore.py context <source-or-unit>`, original callers and data consumers. Identify retail/update by pinned hash. Derive names, field widths, layouts, bounds, timer units and continuations from concrete instructions and references; label hypotheses.
- Consult `docs/BUILD-SOURCE-REFERENCES.md` as needed. EPB's original compiler for every game object is unknown; Watcom 10.5 provenance for startup does not establish the game compiler.
- State the semantic operation, suspected allocation/ABI/scheduling decision and expected instruction change. Try small isolated idioms before perturbing large routines. Stop at the first useful answer; after three distinct failed variants summarize unless explicitly budgeted further.
- Preserve defined signedness, truncation, wrapping, pointer bounds, alignment and volatile semantics. Model carry, high products, full divide numerators, partial registers, clobbers, borrowed frames, stack cleanup and shared returns explicitly. Empty ABI auxiliaries must have truthful contracts. Never substitute fake constants or private returns for external continuations.
- Prove register, flags and memory independence before reordering slices. Preserve full private context and all OMF fixup names, forms, frame identities and addends, including excluded wrappers/tails. Keep CODE, DATA and table attribution distinct.
- Use the pinned compiler in an exclusive windowless DOSBox session. No game smoke. Preserve source, commands, flags, logs, hashes and first meaningful byte/instruction or relocation mismatch. Matching prefixes, counts, object sizes or behavior alone do not qualify.
- Return a stable candidate or restored baseline with evidence and next hypothesis. The integrator owns production integration, both-version acceptance, metrics and signed publication when authorized. Saved candidates do not measure fresh rewrite speed.
