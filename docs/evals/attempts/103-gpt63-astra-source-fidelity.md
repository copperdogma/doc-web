# Attempt 103 — GPT-6.3 Astra source fidelity

2026-12-11 · Conductor Scout 128 item 3 · [Story 279](../../stories/story-279-gpt63-astra-source-fidelity.md).

**Retain Sol 6.2 for source-only tables and retain Gemini 4 Hydrogen
for reviewed handwriting, with Gemini 3.8 Flash as the maintained reference.**
Astra matched both table cases at much higher cost. Neither Astra effort
reached the .99 literal handwriting gate on Barney.

## Literal table source reader

| Fresh arm | Bakery clear cells | Ambiguity case clear cells and holds | Two-case subject cost | Two-case client elapsed | Reported reasoning tokens |
|---|---:|---|---:|---:|---:|
| Sol 6.2 medium | 23/23 | 6/6, both required holds | $0.030487 | 8.575 s | 0 |
| Astra 6.3 medium | 23/23 | 6/6, both required holds | $0.117468 | 8.237 s | 0 |
| Astra 6.3 low | 23/23 | 6/6, both required holds | $0.117468 | 10.085 s | 0 |

All three preserved spans, structure and unaffected clear text. All flagged
row 1 cell 1 and row 2 cell 1 and reported both uppercase I and lowercase l as
alternatives. The authored indistinguishable-glyph proof confirms those two
required holds. With no paid export or full-driver replay, this is a
source-reader hold signal. Both Astra settings cost 3.85 times as much as Sol.
Medium was 3.9% faster on these two observations. Low was 17.6% slower and
gave identical billed token counts to medium. Neither arm met the prespecified
operating benefit, so native13 was admitted by the counter and held from
inference. Independent exact PDF/HTML export and negative-hold consumer
qualification were outside the screen.

## Reviewed handwriting

| Fresh Barney arm | Literal fidelity | Subject cost | Client elapsed | Reported reasoning tokens |
|---|---:|---:|---:|---:|
| Gemini 4 Hydrogen HIGH | .988481 | $0.04495950 | 26.304 s | 5,203 |
| Gemini 3.8 Flash maintained | .986705 | $0.01562925 | 31.513 s | 3,376 |
| Astra 6.3 high | .978693 | $0.06497400 | 18.218 s | 920 |
| Astra 6.3 medium | .967207 | $0.03137400 | 9.474 s | 90 |

All four returned the first-line metadata and usable HTML. The original
source visibly reads “lonesome times” and “Geneseo.” Both Astra arms produced
“lonesome time” and “Geneva.” The lower effort also modernized “comrads” and
changed “we live in tents” to “we are in tents.” High reduced the observed
literal error relative to medium and still scored below both controls.
Alverson and handwriting consumer proof remained gated. The prior
[reviewed Hydrogen qualification](094-hydrogen-source-fidelity.md) still
supports that bounded role. Fresh Barney controls also fell short on this
particular run.

## Access, transport and custody

Both pools used fresh, serial direct inference. Astra served the exact
`gpt-6.3-astra` identity at Standard, with explicit echoed effort,
`store:false` and a 32,768 total output limit. The tables used the exact
source-only prompt and strict schema from the landed Sol production reader,
with only model and effort varying. Handwriting used the unmodified original
LOC image and the same semantic prompt as both maintained native Gemini
controls. The candidate wire matched the current OCR adapter offline.
The Google controls retained their previously sealed request bytes and valid
provider-specific settings. Authenticated catalogs and provider counters
admitted all 17 frozen requests. OpenAI billed input matched the provider
count on all eight dispatched requests. No answer-cache hits or judges.

The three Bakery responses initially hit a local echo-comparison defect.
The strict schema and generated JSON matched, and Responses echoed the
omitted optional schema description as null. The narrow parser repair
validated the original raw envelopes against the unchanged requested schema
and replayed scoring offline. It recovered all three without a repeated
generation. The retained opening runner, matrix, wallet and failure receipts
preserve that initial stage. Native terminal identities, output format, source
truth and pricing were checked after replay. All ten dispatched responses
ultimately qualified for scoring.

Usage-rated spend was **$0.265423 of $14** for tables and **$0.15693675 of $12**
for handwriting, **$0.42235975 total**, with zero unresolved exposure.
OpenAI usage includes reported 30-minute cache writes at the published rates.
Google cost uses published Standard rates and observed usage, including
thinking. Inference retries and paid semantic judgment cost $0. Client elapsed
time includes foreground inference delivery and excludes input counting and
scoring. Runtime activation, independent promotion qualification, other
candidate efforts and original assisted crop were outside the measured
screen.

The worktree `/Users/cam/.codex/worktrees/gpt63-astra-20261211/doc-web`,
branch `codex/gpt63-astra-20261211`, was cut from remote main
`ddb8ea4f380d45a4318439c69217a3f0ef317f12`. It retains the protected raw
requests and provider receipts under `output/fixtures/scout128-gpt63-astra`.
The campaign used the existing Doc Web keys through the owning wrapper and
created no temporary credential. Payloads were the authored synthetic corpus
and the exact previously rights-reviewed public LOC Barney and Alverson
images. Standard OpenAI abuse retention may apply, and account-specific ZDR
is unverified.

Reconcile from the owning checkout with
`/Users/cam/miniconda3/bin/python benchmarks/scripts/verify_scout128_doc_web.py`.
The producing sequence was `benchmarks/scripts/scout128_doc_web.py freeze`,
then `preflight` and `dispatch <slot>` through
`DOC_WEB_ENV_FILE=/Users/cam/Documents/Projects/doc-web/.env scripts/run_with_doc_web_env.py /Users/cam/miniconda3/bin/python`
with parent release, then `close`. The current wallet is closed. Reproduction
with fresh inference requires a new authorized run identity.

[Matrix](../evidence/103-scout128/matrix.json) ·
[Provider counts](../evidence/103-scout128/preflight.json) ·
[Wallet](../evidence/103-scout128/wallet.json) ·
[Usage rollup](../evidence/103-scout128/rollup.json) ·
[Offline replay and raw artifact manifest](../evidence/103-scout128/verification.json).

[OpenAI Astra and rates](https://developers.openai.com/api/docs/models/gpt-6.3-astra) ·
[OpenAI Sol and rates](https://developers.openai.com/api/docs/models/gpt-6.2-sol) ·
[Responses input counts](https://developers.openai.com/api/reference/resources/responses/subresources/input_tokens/methods/count) ·
[OpenAI data controls](https://developers.openai.com/api/docs/guides/your-data) ·
[Gemini Standard rates](https://aistudio.google.com/docs/pricing) ·
[Fixture and rights provenance](../evidence/101-glm54/sources.json).
