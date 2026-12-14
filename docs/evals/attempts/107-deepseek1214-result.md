# Attempt 107 — DeepSeek V4.1 Flash 1214 source fidelity

2026-12-14. [Story 280](../../stories/story-280-deepseek1214-source-fidelity.md),
Conductor Scout 129. **Reject the tested high/32768 setting for handwriting
and assisted detection. Retain the existing reviewed paths.** The table
reader remains on GPT-6.2 Sol. This execution supersedes the access question
for the approved public inputs during the temporary account window. Preserve
the [Cloudflare capacity](104-deepseek1214-source-fidelity.md),
[DeepSeek policy](105-deepseek1214-upstream.md) and
[redirected preflight](106-deepseek1214-preflight.md) evidence.

## Fresh public source comparisons

| Barney reader | Literal ratio | Request seconds | US$ subject | Reasoning tokens |
|---|---:|---:|---:|---:|
| DeepSeek high | .914901 | 39.113 | .00691995 | 10869 |
| Gemini 4 Hydrogen HIGH | .987396 | 18.698 | .03138450 | 3388 |
| Gemini 3.8 Flash | .981322 | 17.753 | .01022925 | 1939 |

All three returned first-line metadata and HTML, and all missed .99.
DeepSeek reversed “father had gone to see him” to “father has not gone to
see him” and lost the straw and cedar bedding sentence. The actual 640×502
source spread and frozen transcription support these material misses.
The direct owner scorer measures literal similarity. No paid rubric judge.
Hydrogen led this single comparison. Retain the reviewed Hydrogen role on
prior independent evidence and the Flash runtime reference. No promotion to
Alverson, Wills or image/PDF consumer qualification.
[DeepSeek](../evidence/107-ds1214-upstream/ocr-barney-ds.score.json),
[Hydrogen](../evidence/107-ds1214-upstream/ocr-barney-hydrogen.score.json),
[Flash](../evidence/107-ds1214-upstream/ocr-barney-flash.score.json).

**Image011.** The strict candidate detector cost $0.00598185 in 38.901 s.
Its Gemini caption request added $0.014142 and 20.291 s. Total model
work was $0.02012385 and 59.192 s, excluding local processing. The actual
Paddle-assisted driver emitted four crops. [Fixed source regions](../evidence/107-ds1214-upstream/scout129-ds1214-crop-p12-candidate-pixels.json)
lost 5,399 dark pixels of logo lettering and date, 139 of seal and 444
and 296 at signature endpoints. No interior caption pixels were retained.
Visual review shows the bottom of the logo date cut off and both signatures
truncated. The descriptive geometry score .4865 uses a two-region golden
without hints, so it did not decide this four-region comparison.
An offline driver replay reproduced all four output hashes.

Gemini 3 Flash Preview returned ambiguous coordinate arrays on both
attempts. The actual caller rejected them and its fallback needed a different
caption count. Sharing the approved receipt became impossible. Distinct
response IDs carried identical visible answers. The first response cost
$0.02412050 in 34.954 s and the one unchanged format recovery cost $0.02412050
in 31.387 s. There is no fresh control pixel score or relative geometry win.
This control contract failure remains separate from the candidate's absolute
source loss. Retain assisted detection with manual veto, no portrait or
publication qualification. See the [crop ledger](../evidence/107-ds1214-upstream/wallet-crop.json).

**Tables.** The [OpenAPI check](../evidence/107-ds1214-upstream/table-admission.json)
still found no exact pre-dispatch counting of the original multimodal
request including schema. Low and the conditional high arm were unmeasured.
No operational settings sweep or new golden was justified.

## Access, spend and custody

[Public sources](../evidence/107-ds1214-upstream/sources.json) only, with
explicit acceptance of possible retention/training. The coordinator managed
temporary account access. This owner made no settings changes. The
[preflight](../evidence/107-ds1214-upstream/preflight.json) and immediate
catalog recheck did not yet show DeepSeek in the authenticated list. The
actual two successful Chat Completions responses and matching generation
receipts proved DeepSeek access in YYC for that window. The same two
requests were issued once each without response caching, fallback or
concurrent generation. Served alias `deepseek/deepseek-v4.1-flash-1214`
and canonical `deepseek/deepseek-v4.1-flash-20261214` matched.
The [matrix](../evidence/107-ds1214-upstream/matrix.json) reproduces all
20 Attempt 105 bodies exactly. Both responses finished normally. The
original 5100×6600 crop image and strict schema passed. High was requested
on both. The actual effort level was not independently attested and no
within-task effort comparison ran. Broader reliability and future account
access are unproven.

The preliminary Cloudflare quote of $0.075/$0.30 per million was for a
different endpoint. Each DeepSeek dispatch reserved $0.385 at peak
$0.30/$1.20 including headroom for 8% credit overhead. Generation receipts
charged $0.15/$0.60 per million, including reasoning. The two DeepSeek
responses cost **$0.01290180**. [Google usage](https://ai.google.dev/gemini-api/docs/pricing)
rated at $0.10399675 including caption and recovery, giving **$0.11689855**
combined service cost. The separately reserved $0.001032144 rounds each
Router credit provision up to nanodollars. It was not an observed invoice
charge. The [OCR](../evidence/107-ds1214-upstream/wallet-ocr.json) and crop
wallets therefore account for $0.049087296 and $0.068843398 respectively,
**$0.117930694 of $8 with $0 unknown**. No paid judging. The public-only
results do not qualify a private route.

[Manifest](../evidence/107-ds1214-upstream/manifest.json) and
[verification](../evidence/107-ds1214-upstream/verification.json) bind
protected receipts and producer hashes. In the retained worktree run
`/Users/cam/miniconda3/bin/python benchmarks/scripts/scout129_resumed_verify.py`
offline. The verifier checks raw identity, usage, charges, response hashes,
OCR, both control failures and the pixel replay. Its control equality
check covers visible text, excluding distinct provider thought signatures.

Historical sequence below, for provenance only. Do not reissue calls from
closed wallets. The prior source files and public Wills image came from
Attempt 104. A new run needs a fresh identity and authorization.

```sh
P=/Users/cam/miniconda3/bin/python
export DOC_WEB_ENV_FILE=/Users/cam/Documents/Projects/doc-web/.env
run_doc_web(){ "$P" scripts/run_with_doc_web_env.py "$P" "$@"; }
doc_eval(){ run_doc_web benchmarks/scripts/scout129_resumed.py "$@"; }
doc_driver(){ run_doc_web tools/scout129_resumed_crop_runtime.py driver "$1" "scout129-ds1214-crop-p12-$2" 12; }
doc_eval freeze
doc_eval preflight
run_doc_web tools/scout129_resumed_crop_runtime.py prepare
doc_eval send ocr-barney-ds
doc_eval send runtime-12-candidate-detector-4
doc_eval score ocr-barney-ds
doc_driver candidate candidate
"$P" -c 'from benchmarks.scripts import scout119_crop_audit as a;from pathlib import Path;a.E=Path("docs/evals/evidence/107-ds1214-upstream");a.main()' scout129-ds1214-crop-p12-candidate 12
doc_eval send runtime-12-control-detector-4
doc_driver control control
doc_eval send ocr-barney-hydrogen
doc_eval send ocr-barney-flash
doc_eval score ocr-barney-hydrogen
doc_eval send runtime-12-control-detector-4 --recovery
doc_driver control control-replay
doc_eval score ocr-barney-flash
doc_driver candidate candidate-replay
```

Both control driver commands stopped before producing a final manifest.
After inspecting the first log, the owner recorded the confirmed parser
failure as recoverable in the existing ledger before the single recovery.
The final replay used closed wallets and the existing caption receipt.
