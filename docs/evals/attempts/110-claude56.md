# Attempt 110 — Claude Opus 5.6 and Sonnet 5.6

[Story 283](../../stories/story-283-claude56.md) · Scout135 item 1 · 2026-12-21 ·
codex/claude56 · base 11e61bbb52132abc483d34930179bd0f90067d3e.

Keep reviewed Hydrogen rescue, Flash OCR, Flash Preview assisted crops with
operator review and Sol 6.2 table review. This is a one-case screen per lane.
No deployment, private input, credential transfer, or paired promotion claim.

## Scope

[Opus](https://platform.claude.com/docs/en/models/opus-5-6/overview)
claude-opus-5-6 at $4/$20 per million and
[Sonnet](https://platform.claude.com/docs/en/models/sonnet-5-6/overview)
claude-sonnet-5-6 at $2/$10. Exact owner catalog and served identities.
Direct global Standard /v1/messages with output_config.effort,
adaptive thinking billed within output. No sampling overrides, forced tools,
prefill, fallback, hosted tools or subject cache. Public and authored synthetic
only, possible 30-day retention, no default training, no ZDR assumption.
Serial, first case qualifies native transport and owner harness using the
unchanged prompt and original image. Independent sessions. No paid judge,
Promptfoo matrix or rubric aggregate. Use owner native source scoring and
visual inspection per Attempt 108. Sustained throughput unknown.

## Literal handwriting

Public LOC Barney. First-line metadata and HTML qualified. High allowed
32768 output tokens. Both missed the .99 threshold with enough headroom
for one conditional xhigh 65536 comparison each. Effort requested, no
independent effort echo. These calibrations use the same exposed page.
No broader inference, Alverson, independent Wills, or image/PDF export.
The opening of the left column has “old grove” in the reference.
Both Claude high answers read “ald grove”. The mark after Welthy is
ambiguous in the [scan](../../../testdata/handwritten-notes-barney-real-images/page-001.jpg).
Retain the original reference. These are literal mismatches, with no
evidence for silently modernizing the transcription.

| Model | Ratio | Seconds | USD |
|---|---:|---:|---:|
| Opus high | .987406 | 4.090 | .017324 |
| Sonnet high | .982380 | 9.274 | .017802 |
| Opus xhigh | .988117 | 7.422 | .027604 |
| Sonnet xhigh | .980956 | 15.482 | .025102 |
| Hydrogen high | .986321 | 44.255 | .075717 |
| Flash 3.8 | .977907 | 103.957 | .06194925 |

Opus high improved literal agreement slightly over Hydrogen at lower
cost and latency on this page. The absolute gate controls. Reopen on
evidence of better literal accuracy, including ambiguous small marks.

## Native structured outputs

Both exact Bakery count requests rejected the four-coordinate array
constraint (HTTP 400 minItems). Both Image011 requests initially
rejected image/jpg. JPEG magic verified, changed the media type to
image/jpeg with unchanged bytes. Both then rejected minimum/maximum
for numeric coordinates (HTTP 400). No inference on these rejected
requests. Capture in *.count.json logs status and type only.

One diagnostic per lane and model followed Anthropic's
[SDK guidance](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/sdk-helpers).
Move unsupported bounds into descriptions and validate against the
full owner schema offline. These answers measured capability only.
The ledger's eligible field tracks complete native responses under
the submitted contract and table count agreement. Diagnostic filenames
always indicate reduced transport enforcement regardless of this flag.

Bakery low 32768. Both recognized 23/23 cells, preserved spans and
spelling including Il1-O0 and recieve with no unwarranted uncertainty.
Counts matched at 6295 tokens. Opus cost $.031400 in 2.780s and Sonnet
$.015700 in 2.313s. No strict parity, paired Sol spend, ambiguous
page or downstream exports. Reopen when the full native contract works
or an owner decision permits qualifying local constraint enforcement.

Image011 high 32768. Opus grouped the seal and signatures per prompt,
Sonnet split the three. Cost $.050316 in 12.017s and $.033078 in
12.971s respectively. No direct admission. Diagnostic geometry is
pre-cleanup only. The original dark-pixel masks and issued coordinates
use the native 5100 × 6600 page. The no-hint scorer is descriptive
because its grouping differs. No caption calls, driver, page 122,
independent publication proof or measured final crop quality.

Opus missed 302 logo and 175 signature dark pixels and included
57,757 printed caption pixels. Sonnet missed 2992 seal and 740 signature
pixels and included 26,308 printed caption pixels. Pre-cleanup proposal
masks only. Flash Preview's 8192 cap truncated at 35.417s and $.0254615.
One operational recovery at 16384 with unchanged input.

## Replay and provenance

[Claude](../evidence/110-claude56/anthropic.json) in microdollars,
[Google](../evidence/110-claude56/ledger.json) in nanodollars and
[replay evidence](../evidence/110-claude56/audit.json). Google templates
in matrix.json preserve the exact prior prompt, image and schema.
claude-plan.json binds each conversion. No Helium paid calls.
Reservation split $15 Claude, $6 Gemini and $2 unused for Sol.
The owner wrapper used existing keys without transfer. Historical
commands from the isolated worktree with PYTHONPATH=. and Python 3.12.11.
Do not reopen these ledgers.

~~~bash
P=/Users/cam/Documents/Projects/doc-web
ownerpython(){ "$P/.venv/bin/python" "$P/scripts/run_with_doc_web_env.py" .venv/bin/python "$@"; }
ownerpython benchmarks/scripts/scout135.py freeze
for x in opus-barney sonnet-barney opus-image-positive sonnet-image-positive opus-runtime-12-candidate-detector-4 sonnet-runtime-12-candidate-detector-4 opus-barney-xhigh sonnet-barney-xhigh; do
  ownerpython benchmarks/scripts/scout135.py "$x"
done
for a in opus sonnet; do
  ownerpython benchmarks/scripts/scout135_repair.py "$a-runtime-12-candidate-detector-4" mime
done
for a in opus sonnet; do
  for x in image-positive runtime-12-candidate-detector-4; do
    ownerpython benchmarks/scripts/scout135_repair.py "$a-$x" diagnostic
  done
done
ownerpython benchmarks/scripts/scout135_control.py admit
ownerpython benchmarks/scripts/scout135_control.py barney-gemini-4-hydrogen barney-gemini-3.8-flash runtime-12-control-detector-4
ownerpython benchmarks/scripts/scout135_recover.py
PYTHONPATH=. .venv/bin/python benchmarks/scripts/scout135_audit.py close
~~~

Offline replay omits close on the final command with ignored
output/fixtures/scout135 and the owner Onward image intact.
Setup initially resolved uv pip to Miniconda. Restored the six changed
package versions, removed only the four new packages, verified package
metadata and imported the relevant modules. See
[environment](../evidence/110-claude56/environment.json). Cache state
and byte-for-byte installation metadata equality unverified. Subsequent
setup used explicit --python .venv/bin/python.

## Closeout

Flash Preview recovery 43.891s, $.0304925. Four raw boxes missed 237 seal
and 740 signature pixels, included 26,308 caption pixels. No proposal
cleared all masks. Retain manual review. Retry only with native constraints
and better boundary evidence. Attempt total $0.41194625 of $23, including
$0.218326 Claude, $0.19362025 Google, no paid judge or unknown exposure.
Both ledgers closed. All eight Claude outputs replayed, including
original host schema checks, and four Google receipts reconciled.

The exact producer snapshot is Git commit
`2b3def87d2268a27a4a8b503bbfb2bbb01468271`. All 74 entries in the
audit manifest matched at closure. Subsequent formatting and closed-ledger
guards are outside the producing snapshot. The current offline auditor
compares the total and proposal scores with the sealed results.
