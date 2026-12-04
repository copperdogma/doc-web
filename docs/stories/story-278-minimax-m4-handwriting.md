---
title: "MiniMax M4 reviewed handwriting evaluation"
status: "Done"
priority: "Medium"
ideal_refs: ["req:3", "req:6"]
spec_refs: ["spec:4", "spec:8"]
adr_refs: []
depends_on: ["277"]
category_refs: ["spec:4", "spec:8"]
compromise_refs: []
input_coverage_refs: ["handwritten-notes"]
architecture_domains: ["ocr_and_extraction"]
roadmap_tags: []
legacy_system: ""
---

# Story 278 — MiniMax M4 reviewed handwriting evaluation

## Decision contract

Scout 125, item 1 authorizes a $7.50 inclusive cap and a progressive public-source comparison. Freeze Doc Web's original LOC Barney and Alverson image/prompt pairs and the prospectively frozen Wills page from Attempt 101. Each subject receives the same original image bytes and same semantic prompt. Compare fresh pinned OpenRouter `minimax/minimax-m4-20261203` on Minimax at high with a 32,768 combined output limit against native Gemini 4 Hydrogen HIGH and Gemini 3.8 Flash at each maintained setting. Run serial independent requests with no subject-output reuse. Require terminal model/version/provider proof, delivered source, valid first-line metadata and usable HTML. Use the maintained literal similarity scorer and direct line-by-line source adjudication without a paid judge.

Start on Barney. Require at least .99 with no material omissions, inventions or normalizations on each passing page. A valid candidate gate failure ends candidate progression. Capture the fresh matched Barney controls for the comparative result. A Barney pass advances to Alverson and then the independently frozen public Wills page. Qualification also requires a material source-fidelity gain or at least 20% lower cost or latency at parity without worsening the other operating metric, then actual image/PDF export replay. Replace only an eligible reviewed handwriting role, with the original first reader, disagreement/provenance handling and review intact. Ordinary Flash remains the runtime reference. No private payload may go to the selected route, which has no verified ZDR and may retain or use inputs for model improvement. This experiment does not extend the model's eligibility to all handwritten inputs.

Use a serial locked reservation ledger with conservative cold rates and fee allowance, capped at $7.50. Reserve $0.973707264 per M4, $0.54 per Hydrogen, $0.27 per Flash. Allow one recovery per arm for confirmed transient transport failure and no semantic reruns or thinking sweep. Preflight exact Google input count, immutable hashes, route rates and same-generation receipts. Unresolved charges retain their full reservation. Read the existing Doc Web credential through its owner wrapper.

## Workflow gates

- [x] Build complete
- [x] Validation complete or explicitly skipped by user
- [x] Story marked done via /mark-story-done

## Work log

20261204 — Closed the progressive selection after a valid first-case miss.
M4 was .865928 versus fresh Hydrogen .986695 and Flash .984505 on Barney,
below the .99 gate. Source review confirmed omissions. Held Alverson, Wills and
consumer replay under their predeclared entry condition. All three generation
receipts settled, $0.212907180 accounted and $0 unresolved. Offline receipt
and score verifier and ten maintained handwriting scorer tests passed. The
reviewed Hydrogen and ordinary Flash roles are retained.

## Evidence

- [Attempt 102](../evals/attempts/102-minimax-m4-handwriting.md)
