# 109 — Synthetic table specialization, offline preparation

2026-12-21 · Story 282 · Base f1e731a · Initial preparation cost $0.

[Subsequent approved run](#hosted-validation-results)
Keep GPT-6.2 Sol medium. No cloud objects, model training or production changes.

## Final disposition — Scout 134

Cam ended the investigation after the worked-example comparison. Keep
reviewed Sol. No fine-tuning, Cloud setup, new targets or deployment.
The proposed $10 envelope below was never a spending authorization.
Actual rated usage for 60 calls was $0.212800. All token counts reconciled.

Both Flash-Lite variants scored 0/20 against Sol at 13/20, a raw
difference of **−65 percentage points** each. Retaining Sol changes
production performance by zero. The examples improved exact text by one
page and located two additional covered cells relative to the first prompt.
These are development results. The prompt was revised after seeing validation
errors and both runs share the same 20 pages. No independent confirmation
was attempted on the reserved 30 pages. Train, validation and test have
disjoint layout tuples and pixel hashes but share one generator.

Classify wrong coordinates, ownership and missed covers as model errors.
Extra holds fail exact matching even when prudent. Ambiguous glyphs remain
a limitation of the synthetic reference. No golden was changed.

## Reproduce

From the repository root with the Doc Web Python environment, Pillow 11.3.0
and macOS supplemental fonts. The retained corpus is in ignored
`output/story282-v1`. Use a new directory for each rebuild.

```sh
export PYTHONPATH=.
python benchmarks/scripts/table_sft.py build --root output/282-rebuild
python benchmarks/scripts/table_sft.py verify --root output/282-rebuild
python -m unittest discover -s tests -p test_table_sft.py
```

[Seal and cost scenarios](../evidence/109-table-specialization/summary.json).
Verify and score compare the manifest with that seal. A different rasterizer
or font version may require restoring the original images. No external
corpus, model outputs or prior evaluation pages were included. The generator
uses Pillow directly for controlled occlusion and exact pixel coordinates.
The existing PDF generator requires ReportLab and produces additional PDFs
unneeded for this source-image experiment.

100 training, 20 validation and 30 test images have 10/2/3 distinct layout
tuples (columns, rows, grouped header width, first column span). Every fifth
page has a covered cell with no inferred answer. Verification checks hashes,
unique RGB pixel content, split membership, template parity, label schema and
self-comparison. Manually inspected validation 115 for merged ownership,
covered-cell location and legibility. No model has seen the test examples.
One shared renderer and limited vocabularies constrain generalization. The
hold cases are obvious occlusions. Separate glyph ambiguity, independent
layouts, real scans and consumer export remain required for qualification.

## Comparison protocol

Keep test images, manifest and gold local until final evaluation. Never
include the test split in a tuning job. Training and validation templates
follow [Google image SFT](https://docs.cloud.google.com/gemini/platform/models/capabilities/tuning/image)
with a deliberately unbound bucket name. Validation may be scored locally.
After separate approval, first compare the untuned model against Sol on
validation. Use the actual source-only prompt and original schema. Stop on
count mismatch as in [108](108-helium-source-fidelity.md). Skip training if
prompting already meets the target. Freeze any chosen tuned endpoint before
test access.

```sh
python benchmarks/scripts/table_sft.py score --responses validation.jsonl
python benchmarks/scripts/table_sft.py score --responses final.jsonl --split test --tuned ENDPOINT_ID
```

Supply one JSON object per image per arm with model (gemini-3.5-flash-lite,
gpt-6.2-sol or the distinct endpoint ID), manifest (sealed digest),
sha256 (PNG digest), counted_input, billed_input, usd, seconds and prediction
(the parsed SourcePageReview). Use complete original request token counts
and actual per-request cost including thinking. Offline scoring does not
authenticate receipts. Verify them against native responses before decisions.

Require all visible cells and spans, exact uncertainty locations without
false holds, and valid boxes within 12 px per edge (pilot tolerance).
Held text is diagnostic. Require 20% lower aggregate cost and no mean
slowdown vs Sol on the same pages. Compare the tuned result against the
untuned arm too. A passing screen alone cannot promote a reader.

## Budget boundary

[Cloud pricing](https://cloud.google.com/model-garden/pricing) lists $3 per
million training tokens. Three epochs cost $0.000009 per one-pass token.
The 100 training prompts and labels use 206,434 UTF-8 bytes. Assuming
[1,120 image tokens each](https://docs.cloud.google.com/gemini/platform/models/gemini/3-5-flash-lite)
and one through four bytes per text token gives $1.47–$2.87 before any
wrapper overhead. These are sensitivity scenarios, not price guarantees.
Validation, comparison calls, storage, retries and taxes are excluded.
[Training statistics](https://docs.cloud.google.com/gemini-enterprise-agent-platform/reference/rest/v1beta1/projects.locations.tuningJobs)
expose totalBillableTokenCount as output. No exact pre-job billing guarantee
verified. No gcloud CLI, default ADC file or project environment setting
found in the inspected shell. Confirm project, regional support, permissions,
retention, full token accounting and enforceable spend limits before upload
or paid work. A Developer API key alone does not establish Cloud access.

## First hosted comparison prepared December 21

Read-only checks found the existing doc-web Cloud project with linked billing
and the signed-in user's Owner (Legacy) role. The Agent Platform API
(aiplatform.googleapis.com) offers Enable. Leave it disabled for now.
There is no configured local Cloud project or ADC in the inspected shell.
No bucket access or tuning quotas verified. No service changes or keys copied.

The owner wrapper with DOC_WEB_ENV_FILE pointing to the primary owner .env
found both provider keys. A metadata-only GET of the Google Developer API
v1beta/models/gemini-3.5-flash-lite returned HTTP 200 with countTokens and
generateContent. This establishes catalog visibility only. No actual input
sent during preparation. Verify paid tier and account binding before live inference. Cloud
tuning needs separate access. No Sol authentication test performed.

Run PYTHONPATH=. python benchmarks/scripts/table_sft_preflight.py and compare
with [the frozen schedule](../evidence/109-table-specialization/preflight.json).
The script makes no calls. All 20 validation request pairs use the exact
production schema, source prompt, dimensions and PNG. No training or test
cases selected. The opening set is 101, 105, 111 and 115, one clear and one
covered page from each validation layout. Four pairs are diagnostic only.

Proposed total US$10 across stages, with no spending authorized here.

- $2.50 untuned validation. [Gemini standard](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite)
  at $0.30/$2.50 per million cold input/output including thoughts, MINIMAL,
  high image resolution. Reserve $0.08972 at 26,000 input and 32,768 output.
  [Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol) medium
  retains its $0.50 owner reservation ($2/$10 per million). Four pairs reserve
  $2.35888. Before each additional pair require actual settled spend plus
  $0.58972 within $2.50. No automatic retries, batching or parallel calls.
- $3.50 conditional training allocation. Require a defensible upper bound,
  approved Cloud setup, and regenerate templates matching inference system
  instruction and dimensions before training. Existing templates use a user
  instruction. Reprice and reseal before upload. A Developer API result is
  preliminary. Confirm the base on the same Cloud route as the tuned model.
- $4 conditional remaining evaluation, storage and overhead. Recalculate
  before proceeding. No guarantee that all 30 three-arm test cases fit.
  Unused allocations remain unspent unless separately approved.

For future live execution use a new persistent spend ledger and the owner
wrapper. Pre-count full original requests, check identity, reconcile billed
input exactly, stop on errors or unresolved charges. Run Gemini first on
101 and stop immediately on count mismatch before Sol. Preserve raw receipts
locally. A partial set cannot pass the existing scorer. After 20 complete
pairs run score on validation. Keep Sol unless all existing gates pass.
No training on a count failure or if prompting suffices. The offline
admission predicate was checked at budget equality, one micro-dollar over,
negative spend and unsettled exposure. Request hashes reproduced exactly.

## Hosted validation results

December 21, 2026. Cam approved the synthetic validation comparison up to
US$2.50. All 20 pairs completed in the frozen order, Gemini first, with
40 exact preflight and native input-count matches. No failures of admission,
retries or unresolved calls. No Cloud configuration,
training or final-test inference. **Retain Sol and review.**

| Validation metric | Gemini 3.5 Flash-Lite MINIMAL | GPT-6.2 Sol medium |
|---|---:|---:|
| All page checks passed | 0/20 | 13/20 |
| Exact text pages | 12 | 15 |
| Structure passed | 18 | 20 |
| Pixel bounds within tolerance | 0 | 20 |
| Exact uncertainty set on page | 9 | 13 |
| Correctly flagged obscured cells | 0/4 | 4/4 |
| Additional cells flagged | 13 | 25 |
| Mean generation seconds | 1.850 | 6.840 |
| Usage cost USD | 0.023324 | 0.151800 |

Total $0.175124 from native token usage at published rates, including Sol
cache writes. This is usage accounting before any invoice adjustments.
Timings exclude pre-counts and include different client overheads.
Gemini cost 84.6% less and took 73.0% less time on average. Neither met
the perfect-page threshold. Sol's extra holds increase manual review.

Even dropping the box check entirely would leave Gemini at 5/20.
As an offline diagnostic, scaling Gemini XY coordinates from 0–1000 to
pixels matched only five boxes within 12 px. Do not change the scorer.
Page 101 replaced an em dash with a hyphen. Both readers transcribed
page 105's 0O18 as oO18. A controlled rerender replacing that zero with
a lowercase o changed 989 RGB pixels in Georgia 25. The frozen gold
stands, though such visually similar glyphs deserve review.

The follow-up below tested a prompt with an explicit pixel example and an example of a
covered cell versus an empty one on development pages. Check for systematic
over-flagging and align the training prompt with inference before any tuning.
Only reconsider paid specialization if the remaining errors justify it.
This is one renderer and two validation layouts. No evidence about a
fine-tuned endpoint or real documents.

[Score](../evidence/109-table-specialization/validation-score.json) and
[receipt audit](../evidence/109-table-specialization/validation-audit.json).
The single-use table_sft_live.py ledger and native responses are retained
in ignored output/story282-live. Do not replay this authorization.
With the original output present, PYTHONPATH=. python benchmarks/scripts/table_sft_audit.py
reconciles the original responses, usage, order, image hashes and predictions
before rescoring. Three offline tests, focused lint and graph checks passed.

## Two worked examples — approved follow-up

2026-12-21. One new Flash-Lite MINIMAL pass on the same 20 validation
pages. Training images 005 and 077 with their correct responses illustrate
a covered cell, ordinary blanks, dashes and spans. The prompt explains
pixel conversion and zero-based explicit cell locations. Same frozen
schema, input pixels, budgets per request, model, order and scorer.
All 20 native counts matched. New rated usage $0.037676 of $0.50.
Cumulative including prior paired run $0.212800. No additional Sol calls.

| Validation check | Original Flash-Lite | With examples | Sol |
|---|---:|---:|---:|
| Complete pages | 0 | 0 | 13 |
| Text exact | 12 | 13 | 15 |
| Structure | 18 | 20 | 20 |
| Pixel bounds within tolerance | 0 | 0 | 20 |
| Correct set of uncertainty flags | 9 | 14 | 13 |
| Covered cells correctly located out of four | 0 | 2 | 4 |
| Extra cells flagged | 13 | 10 | 25 |
| All checks except bounds, diagnostic | 5 | 8 | 13 |
| Mean seconds | 1.850 | 1.683 | 6.840 |
| USD for 20 pages | 0.023324 | 0.037676 | 0.151800 |

The second prompt identified a cover on all four affected pages. Only
105 and 110 got the position right. Page 115 marked row 5 instead of 6
and 120 marked row 5 instead of 7. Both failures involved grouped headers
and row spans. Page 101 returned a bottom edge of 867 instead of 315.
Even perfect boxes alone could only lift this run to 8/20. This is one
prompt iteration on exposed validation cases, with only two layouts.
The latency difference between prompts is not established as repeatable.

**Considered and declined.** The possible next experiment was a derived
training target that marks uncertainty inside the affected table cell and
uses one specified coordinate system. Decode to the original schema in
code, deriving row and cell indices from the markup. Prove lossless
round trips and pixel precision on synthetic development examples, including
multirow headers. Keep the original scorer and require a matched untuned
control with that representation to isolate any benefit from tuning.
No Cloud changes, training or final-test calls authorized here.

[Frozen requests](../evidence/109-table-specialization/examples-plan.json)
and [score and native receipt audit](../evidence/109-table-specialization/examples-result.json).
Run PYTHONPATH=. python benchmarks/scripts/table_sft_examples_audit.py
with both retained output directories to reproduce offline. The one-use
live ledger is output/story282-examples. Do not replay paid calls.
