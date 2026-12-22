---
title: "Claude 5.6 source fidelity evaluation"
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

# Story 283 — Claude 5.6 on source fidelity

2026-12-21 Scout135 item 1. Base 11e61bbb52132abc483d34930179bd0f90067d3e.
Direct Anthropic Messages claude-opus-5-6 ($4/$20 per million) and
claude-sonnet-5-6 ($2/$10). Public LOC/Onward and synthetic only,
30-day retention possible, no default training, ZDR unverified.
Follow [Story 281](story-281-helium-source-fidelity.md) fixtures, unchanged
prompt/score/gates, progression and matched control settings, replacing
Helium with each candidate independently. $23 total including recovery.
Serial native REST through owner wrapper. No subject cache or paid judge.
OCR high 32768, one conditional xhigh 65536 on Barney per candidate
only for near miss (>=.98, recoverable ambiguity and measured headroom).
Crop high 32768, table low 32768 strict schema. One operational recovery
per arm and lane. Stop on decisive failure. Count first and reconcile
table, 26K ceiling. Lock reservations before calls including unknown cost.
Retain uncertainty, inspect sources and exports before replacement.
No activation.

## Workflow Gates

- [x] Build complete
- [x] Validation complete or explicitly skipped by user
- [x] Story marked done via /mark-story-done

## Tasks and acceptance criteria

- [x] Measure public Barney with both models and paired controls. Exercise
  the gated higher-effort comparison. Record every ratio and cost.
- [x] Check strict crop and table admission. Preserve rejections and
  separately score diagnostic responses against the original contract.
- [x] Document decisions in Attempt 110 and all three registry entries.
  Reconcile every charge within the inclusive ceiling and close both ledgers.

## Central Tenets

- [x] T0 Preserve exact input, response and code identities.
- [x] T1 Use models for image reading and code for scoring.
- [x] T2 Evaluate before considering replacements.
- [x] T3 Check the original source and preserve uncertain marks.
- [x] T4 Keep benchmark changes isolated from production modules.
- [x] T5 Inspect answers and masks before a decision.

## Work log

Preflight. Both exact models listed via discover-models.py --check-new.

Barney OCR. Both high ratios in [.98,.99), ambiguous compressed marks
after Welthy and strokes under the final left lines, observed cost below
$.02 each, so run both conditional xhigh calibrations. Strict table count
rejected array bounds. Investigate exact schema restrictions before any
diagnostic. Crop MIME preflight rejected, verify bytes before correcting.

Use image/jpeg for confirmed JPEG bytes. For schema count failures
use a diagnostic with unsupported numeric/array bounds described and
enforced locally per https://platform.claude.com/docs/en/build-with-claude/structured-outputs/sdk-helpers.
No promotion from these relaxed wires regardless of their native eligibility.

Both models reached valid handwriting responses on both settings.
All four missed .99. Direct strict array and numeric bounds rejected
during free counting. Original schema validated locally on both
diagnostic output types. Neither can establish direct replacement.
See [Attempt 110](../evals/attempts/110-claude56.md).

Flash Preview detector MAX_TOKENS at 8192. Keep the failure and use one
operational recovery at 16384, same prompt, image and unchanged settings
otherwise. Diagnostic only, no decision based on superiority.

2026-12-21. Flash Preview recovery valid. All raw detector proposals
lost protected pixels. No promotion. Both ledgers closed at $0.41194625.
Offline replay, methodology build/check and git diff --check passed.
No consumer changes. Evaluation evidence retained for review.

2026-12-21. Closed this evaluation. No native structured replacement
qualified so no consumer change or driver run was triggered. ADR-001 and
ADR-002 remain accepted with no change to their follow-ups. Verified
74 artifact hashes against the producer snapshot. Offline replay of
scout135_audit.py reproduced the closed spend and proposal metrics.
Focused pytest on test_scout135_closed, test_handwritten_notes_eval and
test_literal_table_diff passed 73 tests. Ruff passed for the five Scout135
scripts and focused test. Regenerated and verified methodology records.
