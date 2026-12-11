---
title: "Screen GPT-6.3 Astra for literal tables and handwriting"
status: "Done"
priority: "Medium"
ideal_refs: ["req:3", "req:6"]
spec_refs: ["spec:2.1", "spec:2.2", "spec:3.1", "spec:6", "spec:8"]
adr_refs: []
depends_on: ["274", "278"]
category_refs: ["spec:2", "spec:3", "spec:6", "spec:8"]
compromise_refs: ["C1", "C3", "C6"]
input_coverage_refs: ["handwritten-notes"]
architecture_domains: ["ocr_and_extraction"]
roadmap_tags: []
legacy_system: ""
---

# Story 279 — Screen GPT-6.3 Astra for literal tables and handwriting

## Decision contract

Scout 128 item 3 authorizes fresh independent screens with $14 for tables and
$12 for handwriting, inclusive of all inference, recovery and uncertainty.
Use direct Responses Standard with `store:false`, original image bytes, no
tools or subject-output cache, one request at a time. This screen covers
owner-authored synthetic fixtures and the previously rights-reviewed public
LOC Barney and Alverson pages. OpenAI data controls may allow temporary abuse
retention. Provider-account ZDR is unverified. Crop and private inputs are
excluded. The screen cannot change defaults or qualify export/consumers.

Start tables on the synthetic Bakery 23-cell raster, using Astra 6.3 medium
and low at the same 32,768 output-token limit against a fresh Sol 6.2
medium/32,768 control constructed by the landed production source reader.
Score literal fidelity and source geometry against the authored goldens. Every
clear cell and span must match and all genuine ambiguities must be held. A
failed arm stops. Advance each passing arm to the two-hold glyph case. For
native13, use only the best arm that meets both gates and either comes in at
least 20% faster or 20% cheaper than Sol over those two cases, with no more
than 10% regression in the other operating metric. If more than one setting
qualifies, prefer the lower measured cost then lower latency. Run a fresh
Sol comparator on each dispatched case.

Start handwriting on the original public LOC Barney spread. Use Astra high
and medium at 32,768, with the maintained native Gemini 4 Hydrogen HIGH/32,768
and Gemini 3.8 Flash/16,384 as fresh controls. Each request uses the same
semantic prompt and original image bytes. Require valid first-line metadata
and usable HTML, literal source fidelity >= .99, and no material omissions,
inventions or normalization. Compare cost and end-to-end request duration
against both controls. Advance to Alverson only if a passing arm shows
material source fidelity gain or at least 20% lower cost or latency at parity
without worsening the other metric. Among useful passing arms prefer measured
literal fidelity, then lower cost and latency. Direct source adjudication
uses the maintained golden and semantic checks without a paid judge.

Each arm's first eligible response also tests the native contract. Freeze the
requests, confirm offline parity with the production wire builders, then
require authenticated catalogs and native input counting before dispatch.
Reserve under isolated, locked wallets before POST. The maximums include
two Astra recoveries and one Sol recovery for tables, and one Astra and one
Gemini recovery for handwriting, for transient operational faults only.
Retain the full reservation for unknown outcomes.

## Workflow gates

- [x] Build complete
- [x] Validation complete or explicitly skipped by user
- [x] Story marked done via /mark-story-done

## Acceptance and tenet checks

- [x] Freeze source inputs, comparator settings, cost pools and progression rules.
- [x] Complete both matched screens and classify source-backed mismatches.
- [x] Reconcile all inference charges and verify evidence without network access.
- [x] Record both retain decisions in the eval registry and update project records.
- [x] T0 traceability, T2 eval-before-build, T3 fidelity and T5 artifact inspection.

## Work log

20261211-0000 — Predeclared the approved source-reader and handwriting screens
from current remote main. Tables preserve the source-only stage boundary,
while handwriting targets the reviewed OCR role. Source fidelity determines
whether either setting warrants independent consumer qualification later.

20261211-0001 — Completed both fresh screens with the immutable public or
authored cases. Astra medium and low matched Sol's source fidelity and
ambiguity signals across two tables, but neither reached the operating benefit
gate. Astra high and medium missed .99 on Barney with source-backed
substitutions. Retain Sol 6.2, Hydrogen and Flash. Native13, Alverson and
consumer promotion remained gated. Closed independent wallets at $0.42235975
in usage-rated inference with $0 unresolved. Offline replay verified every
receipt and score after the narrow optional schema echo normalization.

See [Attempt 103](../evals/attempts/103-gpt63-astra-source-fidelity.md) and
the [receipt replay](../evals/evidence/103-scout128/verification.json).

20261211-1249 — Verified completion through the saved native receipts and focused
checks. Stories 274 and 278 are Done. This evaluation changed only isolated
benchmark tooling and project records. The actual driver and product suites
were outside this screen. The evaluation registry, changelog and methodology
views record both decisions.
