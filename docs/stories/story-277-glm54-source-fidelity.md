---
title: "GLM-5.4 source fidelity evaluation"
status: "Done"
priority: "Medium"
ideal_refs: ["req:3", "req:4", "req:6"]
spec_refs: ["spec:2.1", "spec:4.1", "spec:4.2", "spec:6"]
adr_refs: ["ADR-001", "ADR-002"]
depends_on: []
category_refs: ["spec:2", "spec:4", "spec:8"]
compromise_refs: ["C1", "C4", "C6"]
input_coverage_refs: ["handwritten-notes"]
architecture_domains: ["ocr_and_extraction"]
roadmap_tags: []
legacy_system: ""
---

# Story 277 — GLM-5.4 source fidelity

2026-12-03. Conductor Scout 124 item 1. Isolated from remote main
`1d61817076e0fd425b1699114656289edeab50ca`. Compare the exact
`z-ai/glm-5.4-20261202` PrimeIntellect route, ZDR and no fallback, with the
current owner recipes. No runtime/default, account or deployment changes.

- Handwriting, US$9.50, high/32768. Fresh Hydrogen HIGH and Gemini 3.8
  Flash controls on LOC Barney, then Alverson, then independent LOC Wills
  page 1. First-line metadata and HTML, actual owner scorer and source review,
  >=.99 on every page and useful quality or cost/time gain. Qualify the actual
  image/PDF recipe before preparing an opt-in-role replacement.
- Assisted crop, US$5.50, high/32768. Original Onward page 12 Image011 then
  page 122 portrait, current Flash Preview control, exact pixels and strict
  schema, genuine shared caption and Paddle-assisted final crop audit. Any
  integral date, lettering, signature or seal loss, or outside caption
  retention stops the arm. Screen only. No manual review changes.
- Literal source tables, US$3, low/32768 vs canonical Sol medium. Require
  exact input count for full original requests, rejecting >26,000 before
  dispatch and reconciling the count with billed input. No candidate generation
  or control inference if this prerequisite fails. At parity require >=20%
  reader savings without latency regression, all clear cells and spans,
  both ambiguity holds, zero harmful substitutions, and consumer replay.

One reserved recovery POST per lane only for an operational fault; do not retry
valid quality misses. No paid judge. Use the frozen owner prompts and scorers
and direct source review. Public LOC and Onward or authored synthetic only.

## Workflow gates

- [x] Build complete
- [x] Validation complete or explicitly skipped by user
- [x] Story marked done via /mark-story-done

## Work log

2026-12-03. Froze independently reviewed eligible sources and task-specific
wallets. The candidate missed handwriting and final crop source gates. Fresh
controls were retained, including the Flash invalid-format answer and a
single valid operational recovery. Tables remained at zero spend after the
original-image count admission check. See [Attempt 101](../evals/attempts/101-glm54-source-fidelity.md).

2026-12-03. Closed Story 277 after verifying exact source and served model
identities, the frozen scorer, the runtime pixel gate and receipt custody.
Registry and generated methodology records reflect the three lane decisions.
The retained evidence explains why the conditional qualification panels did
not open. See [verification](../evals/evidence/101-glm54/verification.json).
