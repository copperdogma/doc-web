# Attempt 102 — MiniMax M4 on reviewed handwriting

December 4, 2026 · Conductor Scout 125 item 1 · [Story 278](../../stories/story-278-minimax-m4-handwriting.md).

**Retain Gemini 4 Hydrogen for the reviewed handwriting recipe and Gemini 3.8 Flash in its existing reference role.** MiniMax M4 received the original public LOC Barney spread, returned complete HTML after a valid first-line metadata record, and failed the maintained .99 literal-fidelity gate. The failure is a source-reading error on this arm. The opening result did not advance to Alverson, the prospectively reserved Wills page or image/PDF export verification.

## Matched results

| Fresh arm, Barney | Literal fidelity | Subject-only cost | Client elapsed |
|---|---:|---:|---:|
| MiniMax M4 high | .865928 | $0.099671 | 314.085 s |
| Gemini 4 Hydrogen HIGH | .986695 | $0.091572 | 65.727 s |
| Gemini 3.8 Flash | .984505 | $0.0136905 | 26.818 s |

All three returned terminal success with valid first-line metadata and HTML. Each missed .99 on this particular input. Earlier reviewed Hydrogen evidence still supports keeping its current role. M4 consumed almost the full output allowance, but returned a valid terminal answer and its source substitutions remain a quality miss. No other M4 effort, broader throughput, Alverson, Wills, or final exports were measured. The single matched page supports the early-stop decision for the tested high setting.

Three generations settled to **$0.204933500** in provider-reported (M4) and usage-rated (Gemini) cost. The conservative 8% fee allowance on the Router charge adds **$0.007973680**, so total accounting is **$0.212907180 of $7.50**, with **$0 unresolved**. There were no retries or paid judgments. The completion evidence preserves JSON envelopes, receipt hashes and safe explicit wire manifests and can be recomputed offline.

## Frozen evidence

All three arms used the same semantic prompt and original LOC bytes. M4 used pinned OpenRouter Chat Completions, `minimax/minimax-m4-20261203` via Minimax, no fallback, high requested and 32,768 combined output/thinking tokens. This OCR lane requires literal text and HTML with first-line metadata. The direct Gemini controls used the maintained native Hydrogen HIGH/32,768 and Flash 3.8/16,384 wires. The frozen request hashes for both controls match Attempt 101 exactly. OpenRouter catalog and Google countTokens qualified the selected wire before generation. The OpenRouter endpoint was absent from its public ZDR registry. Public rights-verified LOC sources only, independently scored with the existing deterministic source-matching scorer and direct inspection of the original spread. Each arm generates its own answer. OpenRouter recorded 128 native cached input tokens for M4 and no cached answer.

The original starts the second passage by describing life in cloth tents and beds of “straw and cedar brush.” M4 dropped the cloth tents and cedar brush and substituted “we had our straw and bed.” It changed the sentence “this is the first thing that ever overwhelmed me” to “this is the first thing that ever was revealed to me.” These clear passages establish decision-bearing omissions and substitutions independently of difficult proper names. M4's visible answer is complete enough to score under the actual output contract, and both Chat Completions and generation receipt report a successful terminal stop. There is no truncation or retry justification. The exact same generation receipt establishes one media item, dated Minimax model, 1,507 native input and 31,794 native completion tokens, including 31,419 reasoning tokens. High was requested; the provider did not independently echo the configured effort.

[Plan](../evidence/102-minimax-m4/matrix.json) · [Preflight](../evidence/102-minimax-m4/preflight.json) · [Closed wallet](../evidence/102-minimax-m4/wallet.json) · [Manifest](../evidence/102-minimax-m4/manifest.json) · [Offline verification](../evidence/102-minimax-m4/verification.json).

Verify from this checkout with `python benchmarks/scripts/verify_scout125_docweb_handwriting.py` and `python -m pytest -q tests/test_handwritten_notes_eval.py`. The receipt verifier denies network access.

The worktree `/Users/cam/.codex/worktrees/minimax-m4-20261204/doc-web` retains the protected raw response and request artifacts. Branch `codex/minimax-m4-20261204-doc-web` started at remote main `bbdc7901e39ec9efc97a5c6b49c4e271eca69dca`. The run used existing Doc Web credentials through the owner wrapper and made no production-path changes.
