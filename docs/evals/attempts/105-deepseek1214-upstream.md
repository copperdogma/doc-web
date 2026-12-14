# Attempt 105 — DeepSeek-only route on OpenRouter

2026-12-14. Scout 129 follow-through under [Story 280](../../stories/story-280-deepseek1214-source-fidelity.md).
**Retain the reviewed Hydrogen and Flash handwriting roles, assisted Gemini
3 Flash Preview detector and canonical Sol 6.2 table reader.** This separate
wallet preserved [Attempt 104](104-deepseek1214-source-fidelity.md).

The [public endpoint listing](https://openrouter.ai/api/v1/models/deepseek/deepseek-v4.1-flash-1214/endpoints)
included DeepSeek, but the [owner catalog](../evidence/105-ds1214-upstream/preflight.json)
returned Cloudflare alone. One pinned DeepSeek-only public Barney request
returned [HTTP 404](../evidence/105-ds1214-upstream/wallet-ocr.json) from
OpenRouter in 112.57 ms at YYC. The account's paid-model training restriction
excluded the single requested endpoint before inference. This is an access
stop, distinct from the earlier Cloudflare capacity stop. No account or
privacy settings were altered. No retry, weaker schema or alternate thinking
setting can qualify a provider excluded by account policy.

The [assisted detector](../evidence/105-ds1214-upstream/wallet-crop.json)
shares the excluded endpoint, so no crop request or driver replay ran.
The [fresh API check](../evidence/105-ds1214-upstream/table-admission.json)
again found no exact pre-dispatch count for the full multimodal request and
schema, blocking [tables](../evidence/105-ds1214-upstream/wallet-table.json)
independently. No candidate answers, control generations, judge, scores,
task timing, comparative economics, reliability estimate or adoption proof.
Reopen vision only on owner access to the approved route or verified
Cloudflare recovery, and tables only with a demonstrated exact count.

## Terms and verification

Cam approved the possibility of retention and training solely on cleared
public and authored fixtures. The candidate request carried no ZDR override
or data collection preference. OpenRouter Chat Completions used
`deepseek/deepseek-v4.1-flash-1214`, canonical
`deepseek/deepseek-v4.1-flash-20261214`, DeepSeek only, no fallback.
Final served identity and thinking usage are unmeasured. [Matrix](../evidence/105-ds1214-upstream/matrix.json)
checked all 20 original request bodies against Attempt 104, allowing only
the provider policy change. Unchanged high/32768 OCR and detector settings,
low/32768 tables planned. No approved effort calibration trigger fired.
The 15 Google free token counts passed and the original image and schema
gates remained intact. No output cache, concurrency one.

The $5 OCR and $3 crop wallets independently guarded the $8 ceiling.
One $0.385 reservation covered full context at $0.30/$1.20 per million
plus 8% overhead. A pre-dispatch policy rejection with no ID, output,
usage or auxiliary services settled at [US$0](https://openrouter.ai/pricing).
All wallets closed, $0 unknown. No further dispatch authorized here.

The [manifest](../evidence/105-ds1214-upstream/manifest.json) binds the
candidate body, protected rejection, implementation and patch digests.
Two verified deltas reproduce the exact executed sources from Attempt 104,
avoiding duplication in version control. Use the first four lines below
for offline reconstruction and verification only. The subsequent historical
commands require a new authorization and new output identity to repeat.

```sh
E=docs/evals/evidence/105-ds1214-upstream
R=output/fixtures/scout129-ds1214-upstream
patch -s -o - benchmarks/scripts/scout129_docweb.py "$E/scout129_upstream.py.patch" | cmp - "$R/scout129_upstream.py"
patch -s -o - tools/scout129_crop_runtime.py "$E/scout129_upstream_crop_runtime.py.patch" | cmp - "$R/scout129_upstream_crop_runtime.py"

P=/Users/cam/miniconda3/bin/python
export DOC_WEB_ENV_FILE=/Users/cam/Documents/Projects/doc-web/.env
doc_eval(){ "$P" scripts/run_with_doc_web_env.py "$P" benchmarks/scripts/scout129_upstream.py "$@"; }
doc_eval freeze
doc_eval preflight
doc_eval send ocr-barney-ds
```

The original execution paths appear in the manifest. Inputs were restored
from Attempt 104's public sources, frozen Wills transcription and original
Wills image. The primary environment was used only through the existing
owner wrapper. The isolated branch and protected evidence remain local.
