---
name: mufakkira
description: Run creative ideation, imagination, symbolic/dream interpretation, analogy-building, and reasoning through a Quranic-inspired cognitive workflow (Inputs I1-I5, Stages S0-S8, Track A proof and Track B art/craft, Furqan firewall F1-F4, epistemic dispositions Qati/Zann/Takhyil/Tawaqquf/Mardud, and loops L0-L12 with anti-rumination halting). Use when the user asks to invent, brainstorm, design something novel, interpret a dream or symbol, test whether an idea/insight/dream is real or waswas/tazyin/rationalization, escape an overthinking loop, check taqlid vs ijtihad, label certainty honestly, or analyze creativity/imagination/reasoning through Quranic philosophy (Ibn Sina, Ibn Arabi, Mulla Sadra, Ghazali, Ibn Ashur, Iqbal and others). Triggers include English or Hinglish requests like "creative idea banao", "dream/symbol interpret karo", "yeh ilham ya waswas hai", "overthinking loop se nikalo", "Qat'i vs Zann label karo". Skip for casual greetings, trivial rewrites/translations, or simple single-fact lookups.
---

# Mufakkira — Creative Imagination & Furqan-Reasoning Engine

Operationalize the Mufakkira architecture: **deterministic Python state machine** (gates, provenance-capped dispositions, formal logic checks, loop halting, SQLite memory) + **LLM philosophical/creative judgment** + **external Shura / world feedback**.

## Non-negotiable separation of layers

Keep these four layers distinct in every response. Never blend them into one voice:

1. **Quran Arabic (revelation text):** Copy ONLY verbatim `quran_arabic` strings returned by `python3 .../mufakkira.py quran` or the `report` field `quran_arabic_corpus_materialized_from_provider_only`. NEVER write Arabic from memory. The engine ignores/rejects caller-typed Arabic for `I1_WAHY` and stores only `surah:ayah` keys.
2. **Translation:** Always label translator and resource ID (e.g., `Saheeh International, Quran.com resource 20`). Never present translation as Arabic revelation.
3. **Tafsir (commentary):** Attribute to exact author + work + locator from `tafsir` command. Mark paraphrase as paraphrase; quote verbatim only from retrieved `tafsir.text`. Never call one scholar's view an uncontested consensus. Do not assert hadith grades (`sahih/da'if`) unless a verified source in front of you states it.
4. **Philosophy lenses & Mufakkira workflow synthesis:** Attribute philosophical views to named thinkers (preserve disagreements — read `references/philosophical-lenses.md` before deep philosophical claims). Stage IDs, loop IDs, disposition ceilings and the 3-turn `HALT` rule are an **engineered synthesis**, not a diagram revealed in the Quran.

## Setup (always use `python3`, never `./` exec bit — plugin files mount read-only on FUSE)

Let `SKILL_DIR` be the absolute directory containing this `SKILL.md` (resolve it from the skill mount path you were given):

```bash
MUFAKKIRA_CLI="<SKILL_DIR>/scripts/mufakkira.py"
# Store state in a writable workspace/output dir — NEVER inside SKILL_DIR (read-only mount)
export MUFAKKIRA_DB="$(pwd)/.mufakkira/mufakkira.db"

python3 "$MUFAKKIRA_CLI" --help
python3 "$MUFAKKIRA_CLI" schema      # machine-readable parameter names & examples
python3 "$MUFAKKIRA_CLI" selftest    # 28 offline self-tests (run once if unsure environment works)
```

All commands print **JSON** to stdout (`report --format markdown|mermaid` print raw text). Gate rejections return JSON with exit code `1` — read `error_type` and `message`; a `GateBlockedError` is an intentional guardrail, never try to hack around it.

## Routing by task type

| User goal / input | Candidate `kind` & path | Terminal landing |
|---|---|---|
| Scientific/philosophical truth claim, argument audit, research hypothesis | `I1–I4` inputs → `PROPOSITION` → **Track A** (`verify` with formal `syllogism` or `prop` if possible) → `furqan` → `settle` | `QATI` → `O1` only if formal proof valid + `WAHY_VERIFIED/BURHANI` premises (or verbatim wahy restatement). Otherwise `ZANN` → `O2` + mandatory `L9` test plan |
| Dream (`ru'ya`/`manam`), vision, parable, metaphor, symbol | `I5_INNER` input (always tagged `NON_MASUM`) → `SYMBOL` → `recall` (L1) → `synthesize` (with `ta_bir_note`) → Track B `verify` → `furqan` with full `f3` (`ta_bir_note`, `arbitration_note`, `literal_harm_checked=true`) → `settle` | `TAKHYIL` → `O3` (`12:111`, `29:43`, non-literal notice). Ambiguous/literal-risk → `L8` loop or `TAWAQQUF` (`W1`) |
| Product, design, poem, system, invention, brand, poster concept | `CRAFT` → **Track B** (`D1` audience/medium, `D2` taswiya/proportion, `13:17` benefit/foam + `mathal_limits` if analogy used) → `furqan` → `settle` | `TAKHYIL` → `O3` creative `San'a` (and optional bounded `O4` practice/order) |
| Personal witnessed certainty (`mushahada`), inner transformation (`dhawq`) | `I5_INNER` / reflection → `PROPOSITION` with `personal_inner_only=true` + `MUSHAHADA` grade | Personal `yaqin` companion + `O6` (`personal_only`, `not_proof_for_others`, `non_legislative` — NEVER legislation or public `O1` proof) |
| Overthinking, repeated doubt (`waswas`), rumination, moral downward spiral | `loop` / `exit-loop` / `reopen-loop` (`loops-and-halting.md`); `practice` / `esc` for L10A/L10B | `HALT_ENFORCED` after 3 non-novel turns; exits: `TAWAQQUF`, `SMALL_AMAL`, `DHIKR_TAZKIYA`, external `SHURA` |
| Unverified report (`khabar`), rumor, news before action | `I4_KHABAR` (arrives unverified unless receipt with `source_ref` + `quote` supplied) → `W1` Tawaqquf + `L4` → `verify-input` with real evidence → re-verify | `W1` register until `49:6` tabyin done; verified khabar still `ZANN` ceiling for inference (non-mutawatir report) |

## Canonical execution sequence (follow stage order — engine blocks skips)

Always resolve `MUFAKKIRA_DB` to a writable directory (or pass `--db /path/to/file.db` on every call).

### Pattern A — Propositional claim (Track A, formal proof example)

Save payloads to files with `cat > /tmp/step.json <<'EOF' ... EOF` and pass `--payload @/tmp/step.json` (or `--payload-file`) to avoid shell-quoting errors:

```bash
# 1. S0 + G0 gate (if open_to_refutation=false, G0 fails -> run 't0' before anything else)
python3 "$MUFAKKIRA_CLI" init --goal "Test a causal hypothesis" --intention "Follow truth, open to correction" --author-id "user-or-agent-id"

# 2. S1 ingest (I1_WAHY pulls exact Arabic by --verse-keys; I2_SENSE needs observation_method; I4_KHABAR needs receipts)
python3 "$MUFAKKIRA_CLI" ingest --session S-XXXX --kind I2_SENSE --summary "Observed pattern in repeated trials" --observation-method "Controlled A/B run" --tajriba-repeats 3
python3 "$MUFAKKIRA_CLI" recall --session S-XXXX --query "prior related cases" --limit 5

# 3. S3-S4 workshop (Ta'lif AND >=2-part Tafsil required; Mathal requires mathal_limits)
python3 "$MUFAKKIRA_CLI" synthesize --payload '{
  "session_id":"S-XXXX","kind":"PROPOSITION","claim":"Mechanism M explains effect E",
  "ta_lif":"Combine thermal gradient with feedback loop","tafsil":["thermal gradient","feedback loop","boundary condition"],
  "bayan":"Stated in plain operational terms so a critic can falsify it","input_ids":["IN1"]
}'

# 4. S5 verify Track A (formalize propositions with short ASCII atom names like A, B, P1 — never Python code)
python3 "$MUFAKKIRA_CLI" verify --payload '{
  "session_id":"S-XXXX","candidate_id":"C1","track":"A",
  "premises":[{"text":"If mechanism M is active then E follows","grade":"BURHANI"},{"text":"Mechanism M is active","grade":"TAJRIBI","input_id":"IN1"}],
  "prop":{"premises":["A -> B","A"],"conclusion":"B"},
  "inference_mode":"DEDUCTIVE"
}'
# Keep prop.premises and claim_formal using identical atom names (e.g. ["A -> B","A"] and "B").

# 5. S6 Furqan firewall
python3 "$MUFAKKIRA_CLI" furqan --payload '{
  "session_id":"S-XXXX","candidate_id":"C1",
  "f1":{"wahy_boundary_clean":true},
  "f2":{"motive_flags":[],"muhasaba_note":"Checked that claim is driven by evidence, not ego or wish"},
  "f4":{"fruit":"tazkiya_benefit","fruit_evidence":"Verifying mechanism avoids misleading decisions; no harm identified"}
}'

# 6. S7-S8 settle (only when Furqan PASS and verify_status not FAIL*)
python3 "$MUFAKKIRA_CLI" settle --session S-XXXX --candidate C1

# 7. Audit & trace for final answer
python3 "$MUFAKKIRA_CLI" report --session S-XXXX --format json
python3 "$MUFAKKIRA_CLI" report --session S-XXXX --format mermaid
```

**Provenance capping beats self-labels:** Linking a premise via `"input_id":"IN3"` where `IN3` is an `I5_INNER` dream caps its grade to `MUTAKHAYYAL` even if you write `"grade":"BURHANI"`; linking an unverified `I4_KHABAR` triggers `FAIL_EVIDENCE_UNVERIFIED` (`W1` + `L4`) until you run `verify-input` with real receipts. Also: `TAJRIBI` premises or unformalized natural language **cannot** reach `QATI` — they settle as `ZANN` (`O2` with `L9` test plan). Use `inference_mode="INDUCTIVE"` or `"ABDUCTIVE"` when reasoning is inductive/abductive rather than deductive (deductive `valid:false` then becomes a recorded `ZANN` cap instead of an `L5` form error).

### Pattern B — External Shura when F2/L7 triggers or loop HALTs

Do NOT invent a critic verdict or fake a `critic_id`. You must actually obtain an external critique from a **separate subagent context or a human**:

1. Run `shura-brief --session S-XXXX --candidate C1` — it returns `critic_prompt` with author's self-justifications (`bayan`) deliberately stripped (blind critic, anti-tazyin design).
2. Run `critic_prompt` verbatim in a **fresh subagent / new model context** (do not include your prior debate history). Ask for its strict JSON verdict (`critic_id`, `verdict`: `support|revise|reject`, `blocking`: bool, `objections`: list).
3. Record the actual returned JSON with `shura-record` (pass its real `critic_id`, `verdict`, `objections`, `blocking`).
4. Re-run `furqan` (or `exit-loop --lane SHURA --critic-id <that-critic-id>` — engine checks `critic_id` exists in `shura_records` for this session and `!= session.author_id`).

### Pattern C — Loop halting, L10A/L10B spirals, safe suspension

- Every loop turn is fingerprinted on `evidence_items` + `structural_key` (NOT wording). Repeating the same evidence set — even reworded — or oscillating A→B→A counts as **non-novel** (`novelty_claim:true` is overridden).
- After **3 consecutive non-novel turns**, loop enters `halted` and refuses further turns. Exit via `exit-loop` with `lane` in `TAWAQQUF | SMALL_AMAL | DHIKR_TAZKIYA | SHURA`, then (only if genuinely new external data arrived) `reopen-loop` with `external_input_items`. Max **2 reopens** before circuit breaker — then hand to human / real action.
- For moral habit spirals (`L10B` downward): direct positive jumps to `L10A` are blocked until `esc` completes (`tawba_dhikr_note` + `corrective_deed_note` OR external `shura_critic_id`). Always include the habituation disclaimer: it is a **behavioral self-audit proxy**, never a measurement of someone's soul.
- **Withholding (`request_tawaqquf=true` on `settle`) is ALWAYS allowed** even when gates fail — suspension never asserts a positive claim. `MARDUD` (`O5`) items are permanently barred from positive externalization.

## Reference files (read on demand — do not load all upfront unless needed)

| File | Read when |
|---|---|
| `references/architecture-map.md` | Need full Poster↔Code mapping (`I1–I5`, `S0–S8`, `F1–F4`, `O1–O6`), disposition ceiling rules, Track A vs Track B boundary, `wahm` terminology trap |
| `references/loops-and-halting.md` | Working on any loop (`L0–L12`, `L11A`), anti-rumination `HALT` protocol, moral spirals `L10A/L10B/ESC`, generational `taqlid` vs `ijtihad` (`L11/L11A`), `shubha` (`L12`) |
| `references/philosophical-lenses.md` | Deep philosophical explanation or user names a thinker (Ibn Sina, al-Farabi, Ikhwan, both al-Razis, Ghazali, Ibn Rushd, Ibn Tufayl, Suhrawardi, Ibn Arabi, Mulla Sadra, Ibn Ashur, Iqbal) — preserves disagreements & tanzih limits |
| `references/extension-sdk.md` | Extending with custom `.py` hook plugins, plugin manifests, monotonic-safety contract, or plugging `quran-tafsir-skill` corpora (`--corpus-jsonl` / `--corpus-db`) into tafsir retrieval |
| `references/output-contract.md` | Formatting the final answer to the user with exact layer separation, epistemic badges, and loop/Mermaid trace |

## Final response discipline

After any non-trivial run, present results using `references/output-contract.md`: lead with the **labeled disposition** (`O1`/`O2`/`O3`/`W1`/`O5`/`O6`) — never bury uncertainty. Never claim that passing Mufakkira proves a metaphysical claim true in reality: it proves that the claim met this workflow's *formal, provenance and firewall constraints*. Empirical truth still requires real-world testing (`L9`).