# Attempt 104 — DeepSeek V4.1 Flash 1214 source fidelity

2026-12-14. [Story 280](../../stories/story-280-deepseek1214-source-fidelity.md),
Conductor Scout 129 item 2. **Retain all three current workflows.** There
was no valid candidate answer. Access to the authenticated catalog passed.
Cloudflare reported upstream shared-pool exhaustion on all four inference
requests from YYC. The table reader stopped independently before dispatch.

| Surface | Requested comparison | Outcome | Retain |
|---|---|---|---|
| Public LOC Barney | high/32768 vs Gemini 4 Hydrogen HIGH and Gemini 3.8 Flash | HTTP 429 at 2.439 s and .589 s | Reviewed Hydrogen with maintained Flash reference |
| Public Onward Image011 | high/32768 strict detector vs Gemini 3 Flash Preview | HTTP 429 at 2.089 s and .762 s | Assisted Flash detector, cleanup and operator veto |
| Authored literal tables | low/32768 vs GPT-6.2 Sol medium | No equivalent exact pre-dispatch count, zero attempts | Canonical Sol 6.2 |

Times are **failed request durations** only. One unchanged recovery per
vision surface followed at least 95 seconds after that surface's first
rejection. The four error bodies show the same Cloudflare provider and
`upstream_provider_shared_pool` limit. [OpenRouter's classification](https://openrouter.ai/blog/llm-api-rate-limits/)
distinguishes this from key quota and account concurrency. Further prompt,
schema or thinking variation cannot resolve this pre-answer stop.
No served checkpoint or effort acknowledgement, strict output proof,
candidate quality, structural score, rubric, semantic mismatch, throughput,
or successful task cost was measured. No paid control or judge was called.
No high table arm, second page, consumer promotion, default or deployment
change. Do not infer that the model failed to read Barney or detect artwork.

## Evidence and decision

The [authenticated preflight](../evidence/104-ds1214/preflight.json) confirms
the [Cloudflare endpoint](https://openrouter.ai/api/v1/models/deepseek/deepseek-v4.1-flash-1214/endpoints)
for `deepseek/deepseek-v4.1-flash-1214`, canonical
`deepseek/deepseek-v4.1-flash-20261214`, and the
[ZDR registry](https://openrouter.ai/api/v1/endpoints/zdr) with no safety
retention. The [model catalog](https://openrouter.ai/api/v1/models) listed
none, low, high (default) and max. Chat Completions carried a system message,
text and original image, explicit high effort, 32768 total completion tokens
including thinking, no tools or sampling overrides. Required parameters,
Cloudflare only, no fallback and denied collection were enforced. Quantization
and provider rate capacity were unverified. The [frozen matrix](../evidence/104-ds1214/matrix.json)
preserves native prompts, request digests, exact same-source dimensions,
control parameters, count checks and implementation hashes. Fresh serial
independent requests bypassed model-output caches. No generation could be
replayed through the actual runtime. Free Google count checks only used
[owner-cleared public sources](../evidence/104-ds1214/sources.json).
No private payloads.

[Table admission](../evidence/104-ds1214/table-admission.json) checks the
current [OpenAPI specification](https://openrouter.ai/openapi.json). Its
model count is a catalog count. Returned usage cannot enforce the 26000
input ceiling on the entire image and strict schema **before** dispatch.
No equivalent Cloudflare counter for this exact routed request was verified.
Reopen tables only with exact preflight and billed reconciliation. Reopen
vision after a successful dated same-route vision response, or separately
authorize another provider with new price and retention terms.

[OCR](../evidence/104-ds1214/wallet-ocr.json), [crop](../evidence/104-ds1214/wallet-crop.json)
and [table](../evidence/104-ds1214/wallet-table.json) wallets are closed.
Each candidate request reserved $0.187, covering 1,048,576 input plus
32,768 output at endpoint ceilings of $0.15/$0.60 per million and 5.5%
credit overhead. The lower advertised $0.075/$0.30 was not assumed.
[Google prices](https://ai.google.dev/gemini-api/docs/pricing) were checked
for the controls. The initial conservative holds were released only after
checking complete error receipts without a generation ID, choices, usage
or extra services. [OpenRouter pricing](https://openrouter.ai/pricing)
excludes failed attempts from token billing. **US$0 of $8, $0 unknown**
by tariff, without an account-wide billing claim.

## Reproduction and custody

Retain the isolated codex/deepseek1214 worktree for the
[protected receipt manifest](../evidence/104-ds1214/manifest.json).
The native wrapper mapped Doc Web's existing credentials from its primary
environment. The unused temporary generic key was removed by Conductor.
No keys are included in the evidence. From the retained root verify offline
with `/Users/cam/miniconda3/bin/python benchmarks/scripts/scout129_receipts.py verify`.
The following is the original execution sequence for provenance only.
Any live rerun needs separate authority and a fresh identity, wallets and
raw directory. The Wills public image was restored from the sealed prior
Scout 124 fixture and checked against its SHA-256 before freeze.

```sh
P=/Users/cam/miniconda3/bin/python
export DOC_WEB_ENV_FILE=/Users/cam/Documents/Projects/doc-web/.env
run_doc_web(){ "$P" scripts/run_with_doc_web_env.py "$P" "$@"; }
doc_eval(){ run_doc_web benchmarks/scripts/scout129_docweb.py "$@"; }
run_doc_web scripts/discover-models.py --check-new
doc_eval freeze
doc_eval preflight
doc_eval send ocr-barney-ds
run_doc_web tools/scout129_crop_runtime.py prepare
doc_eval send runtime-12-candidate-detector-4
run_doc_web benchmarks/scripts/scout129_receipts.py recover ocr
run_doc_web benchmarks/scripts/scout129_receipts.py recover crop
"$P" benchmarks/scripts/scout129_receipts.py close
"$P" benchmarks/scripts/scout129_receipts.py verify
```
