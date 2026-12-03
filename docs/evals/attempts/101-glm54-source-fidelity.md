# Attempt 101 — GLM-5.4 source fidelity

2026-12-03. Conductor Scout 124 item 1, [Story 277](../../stories/story-277-glm54-source-fidelity.md).
**Retain Hydrogen for the reviewed handwriting job, the existing assisted
detector with operator review, and canonical Sol 6.2 for literal tables.**
GLM’s pinned route returned valid source answers on the two opening vision
tasks. Both failed their source gates. The table lane stopped at admission.

| Lane | GLM-5.4 dated PrimeIntellect | Fresh references | Decision |
|---|---|---|---|
| Barney handwriting | .896974, $0.0077608, 6.980 s, valid first-line metadata plus HTML | Hydrogen .988481, $0.0837945, 58.850 s. Flash 3.8 .982418, $0.0152055, 32.409 s. | Reject the tested handwriting arm. All three missed .99. Keep the existing reviewed Hydrogen role on separate evidence. |
| Image011 assisted crop | All four crops emitted. 24,254 tracked logo/date and 131,474 seal dark pixels lost, plus 740 across both signature endpoints. $0.0131668, 6.721 s detector. | Flash Preview recovery: 22 logo/date and 237 seal dark pixels lost, plus the same 740 endpoint pixels. It retained 26,308 dark pixels from the interior minister caption. $0.0200615, 28.382 s for the valid detector response, plus first $0.0241205 / 34.574 s control format failure. Shared genuine caption request $0.014142 / 20.122 s. | Reject this detector arm for source loss. Both final sets fail their own absolute source-preservation gate. Keep the existing assisted route and operator review. |
| Literal tables | Missing exact original-image and schema request count ahead of dispatch; zero calls. | Existing canonical GPT-6.2 Sol medium/32,768 retains the exact 26,000-token and billed-input reconciliation safeguards. | Defer challenger; table quality and economics unmeasured. |

## Source review

On Barney the source reads “our beds are straw” and “his long and eternal
home.” GLM changed these to “our fed are stairs” and “his long and in count
home,” amid larger clause substitutions and normalized text. All responses
used the same source and semantic prompts, and the maintained scorer and gold
were unchanged. No note about a hard-to-read proper name was used to decide
the outcome. Alverson and the independent rights-verified Wills page did not
advance. Their oracles were frozen before the first output. The conditional
dual image/PDF adoption replay did not advance.

Actual-driver crops directly show the lost logo date, trimmed lower seal and
signature endpoints. Both frozen GLM caption-interior ROIs contain zero
retained dark pixels. Visually, the cropped tops of printed characters remain
at the bottom of both GLM signature crops, beyond what the fixed interior ROIs
measure. The recovered Flash output retained the top printed caption in the
visual audit. Four-crop final geometry scores of .4332/.5215 against the
two-region no-hints golden are descriptive and did not decide the gate.
Portrait, full 13-case and publication-path evaluation did not advance.

The first exact control response was complete but returned unkeyed arrays
including captionless logo and seal regions. The canonical parser could not
resolve orientation and fell back to CV, whose different caption count would
have broken the shared receipt. The first saved-response driver stopped without
a charge or final crop artifact. One predeclared exact-wire operational
recovery returned keyed boxes. No ground truth, scoring, caption request or
runtime policy changed. Both actual-driver final arms used the same genuine
Flash caption receipt and the existing Paddle model and source bytes.
Candidate output was replayed with the network denied, as was the control.

## Route, accounting and custody

Requested `z-ai/glm-5.4-20261202` via OpenRouter Chat Completions, PrimeIntellect
only, required parameters, ZDR with data collection denied, no fallback,
$1.20/M input and $4/M completion price ceilings, high thinking and 32,768
total output. Chat normalized the served label to the public alias. The
generation receipt proved the exact dated ID and PrimeIntellect. OCR reported
1,364 input and 1,531 completion tokens including 1,169 reasoning tokens.
Crop reported 8,959 input and 604 completion including 118 reasoning tokens.
The request records the high setting; independent provider acknowledgement of
its magnitude was not available. The crop request carried the original
5100×6600 JPEG and strict schema. No token-count substitute or image downsize
was accepted for the literal-table admission decision.

Seven model POSTs, including one control format recovery, settled to
**$0.17825160** in returned billing/rated usage. The capped accounting total
was $0.179402618 including a conservative Router credit-fee allowance
($0.107187644 OCR, $0.072214974 crop, $0 tables). Unknown exposure $0, all
three wallets closed. Exact owner credentials were available through the owner
wrapper. Nothing was injected or copied. Original public LOC and previously
cleared public Onward sources only, no paid judges. Source truths came from the
frozen image, transcription, structural scorer and direct visual review.
The isolated owner tree is retained at
`/Users/cam/.codex/worktrees/glm54-20261203/doc-web`,
branch `codex/glm54-20261203-doc-web` at
`1d61817076e0fd425b1699114656289edeab50ca`. Product defaults, primary
checkout, remote and account settings were not changed.

[Matrix](../evidence/101-glm54/matrix.json) · [Route and free counts](../evidence/101-glm54/preflight.json) ·
[Table count blocker](../evidence/101-glm54/table-admission.json) ·
[OCR wallet](../evidence/101-glm54/wallet-ocr.json) · [Crop wallet](../evidence/101-glm54/wallet-crop.json) ·
[Table wallet](../evidence/101-glm54/wallet-table.json) ·
[Crop candidate audit](../evidence/101-glm54/scout124-glm54-crop-p12-candidate-pixels.json) ·
[Recovered control audit](../evidence/101-glm54/scout124-glm54-crop-p12-control-replay-pixels.json) ·
[Source rights](../evidence/101-glm54/sources.json) ·
[Artifact custody](../evidence/101-glm54/manifest.json).

From this retained checkout, run
`/Users/cam/miniconda3/bin/python benchmarks/scripts/scout124_docweb_verify.py`
to recompute OCR scores, charged usage, final source-pixel metrics and crop
hashes from saved receipts without provider calls. For the reviewed source
crop decisions, the detector call time excludes the shared caption and Paddle
pipeline. Whole wall times cannot be compared because the control and
offline repeat reused the caption receipt.
