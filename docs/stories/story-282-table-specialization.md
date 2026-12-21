---
title: "Literal table specialization pilot"
status: "Done"
priority: "Medium"
ideal_refs: ["req:3", "req:6"]
spec_refs: ["spec:2.1", "spec:2.2", "spec:3.1", "spec:6"]
adr_refs: []
depends_on: []
category_refs: ["spec:2", "spec:3", "spec:6"]
compromise_refs: ["C1", "C3", "C6"]
input_coverage_refs: ["scanned-pdf-tables"]
architecture_domains: ["ocr_and_extraction"]
roadmap_tags: []
legacy_system: ""
---

# Story 282 — Literal table specialization pilot

Can supervised image tuning preserve literal transcription and uncertainty
at lower cost than Sol? Prepare synthetic 100/20/30 splits with disjoint
layouts, verify a three-arm offline scorer and establish training economics.
The original offline stage excluded all paid calls. Preserve existing regression sets.
On December 21 Cam approved up to US$2.50 for paired hosted validation
on synthetic pages only. Exclude training, Cloud setup, final test and
runtime changes. The final disposition follows below.
See [attempt 109](../evals/attempts/109-table-specialization.md).

Follow-up approved for US$0.50. Compare a single improved Flash-Lite
prompt on the same validation pages with the saved controls. Use training
examples only. Preserve original scoring and stop at any accounting mismatch.

## Work log and decision

2026-12-21. Cam ended the pilot after the two-example prompt. No training
job, revised targets or rollout. The fine-tuning hypothesis remains untested.
No architecture change or ADR disposition applies.

- [x] Built and verified the 100/20/30 synthetic splits and comparison harness.
- [x] Reconciled 60 approved calls for US$0.212800. Both Flash-Lite prompts
  scored 0/20 versus Sol 13/20. Keep reviewed Sol.
- [x] Replayed both audits offline. Focused pytest passed three tests,
  Ruff passed, and the registry records attempt 109 and its limitations.

## Central tenet verification

- [x] T0. Frozen page hashes and receipts link results to sources.
- [x] T1. The models read the images. Code checks their output.
- [x] T2. No production change followed the failed comparison.
- [x] T3. Exact transcription, bounds and uncertainty remain required.
- [x] T4. The pilot uses the existing reader and comparison modules.
- [x] T5. Inspected rendered examples and the page 105 glyph discrepancy.
- [x] Updated documentation, registry and changelog.

## Workflow Gates

- [x] Build complete
- [x] Validation complete or explicitly skipped by user
- [x] Story marked done via /mark-story-done
