# Mufakkira

**Quranic-inspired creativity, imagination & Furqan-gated reasoning engine — deterministic Python state machine + Kimi/Agent skill plugin + microkernel extension SDK.**

> Companion to **[Mizan Mind](https://github.com/CodeWithJuber/mizan-mind)** (weighing & verification) and compatible with **`quran-tafsir-skill`** corpora for attributed local tafsir.

Built from a four-poster philosophical architecture mapping Qur'anic epistemology and Islamic philosophy of mind (Ibn Sina, al-Farabi, Ikhwan al-Safa, Ghazali, Ibn Rushd, Ibn Tufayl, Fakhr al-Din al-Razi, Abu Bakr al-Razi, Suhrawardi, Ibn Arabi, Mulla Sadra, Ibn Ashur, Iqbal) onto an explicit pipeline:

**Inputs `I1–I5` → Stages `S0–S8` (Dual Track A proof / Track B art & symbol, Furqan gates `F1–F4`) → Outputs `O1–O6`**, governed by **loops `L0–L12`** (including `L10A`/`L10B`/`ESC` and `L11`/`L11A`) with fingerprint-verified anti-rumination halting.

---

## Why this is more than a prompt

Most "thinking framework" skills are prose checklists that the model can skip under pressure. Mufakkira puts the fragile rules in **code** and the philosophical judgment in **prompts**:

| Rule | Enforced where |
|---|---|
| **Exact Quran Arabic only — never model-typed** | Code: `I1_WAHY` ingests only `surah:ayah` keys; Arabic is fetched from bundled SHA-256-verified cache or Quran.com API. DB stores **no** Quran Arabic strings; reports materialize Arabic only via `QuranProvider`. Caller-supplied Arabic is ignored with a warning |
| **Quran text ≠ translation ≠ tafsir ≠ synthesis** | Code + contract: `quran_arabic`, `translation` (named translator/resource ID), and `tafsir.text` (named author + work + locator) are separate fields |
| **Premise grades capped by provenance** | Code: an `I5_INNER` dream linked to a premise caps its grade at `MUTAKHAYYAL` even if labelled `BURHANI`; unverified `I4_KHABAR` triggers `FAIL_EVIDENCE_UNVERIFIED` → `W1` Tawaqquf + `L4` |
| **Formal validity ≠ material certainty** | Code: `QATI` (`O1`) requires machine-verified formal deduction from `WAHY_VERIFIED`/`BURHANI` premises (or direct verbatim wahy restatement). Unformalized nazar or `TAJRIBI`/`MAQBUL` premises land at `ZANN` (`O2` + mandatory `L9` test plan) |
| **Track B art/parable ≠ literal physics** | Code: `SYMBOL`/`CRAFT` pass `D1` audience fit and `D2` proportion/benefit (`87:2-3`, `13:17`) → `TAKHYIL` (`O3`) with `non_literal_notice` and `mathal_limits` (foam test) |
| **`F1` Wahy boundary is non-overridable** | Code: `claims_new_wahy`, `non_masum_as_law`, `tanzih_violation` etc. cause `HARD_BLOCK` → permanent `O5` quarantine. Cannot be overridden by flags or hostile plugins |
| **No endless waswas loops** | Code: SHA-256 fingerprint of `evidence_items` + `structural_key` catches immediate repeats AND `A→B→A` oscillations; 3 consecutive non-novel turns trigger `HALT_ENFORCED` lock; external `SHURA` exit requires a recorded critique receipt from `critic_id != author_id` |
| **Downward moral habit cannot self-jump upward** | Code: `L10B` requires the `ESC` bridge (Tawba/Dhikr + corrective deed OR external Shura) before `L10A` resumes. Explicitly labeled a **behavioral self-audit proxy**, never a soul measurement |
| **Extension plugins cannot weaken guardrails** | Code: **monotonic-safety microkernel** — hooks can add blocks/failures or downgrade certainty (`QATI → ZANN`), never override `F1`, never upgrade certainty, never mutate verified Arabic. Safety-critical hook crashes **fail closed** |

---

## Architecture at a glance

```mermaid
flowchart LR
    I["Inputs I1-I5<br/>Wahy / Senses / Fitra / Khabar / Inner"] --> S0["S0 Tazkiya + G0 Gate<br/>(L0 loop)"]
    S0 --> S12["S1-S2 Intake & Imaging<br/>Tabyin 49:6, W1 Tawaqquf (L4), Khayal/Hafiza (L1)"]
    S12 --> W["S3-S4 Workshop<br/>Ta'bir (L8), Ta'lif - Tafsil (L2), Mathal, Ism, Bayan (L3)"]
    W --> TA["Track A: Truth Claims<br/>Premise audit + Syllogism / SAT check (L5) + Ikhtilaf 4:82 (L6)"]
    W --> TB["Track B: Art & Symbol<br/>Audience fit D1 + Proportion/Benefit D2 (L2)"]
    TA --> F["S6 Furqan Firewall F1-F4<br/>F1 Hard block -> O5, F2 L7 Shura, F3 L8, F4 Fruit"]
    TB --> F
    F --> Y["S7 Y1 Label + Y2 Sukun (2:260)"]
    Y --> O1["O1 Qati 'Ilm"]
    Y --> O2["O2 Zann Hypothesis + L9 Test"]
    Y --> O3["O3 Creative San'a (Takhyil)"]
    Y --> O4["O4 Khilafa (13:11)"]
    Y --> O6["O6 Inner Witness (personal)"]
    O2 --> L9["L9 World Consequence Audit"]
    L9 --> S12
    O4 --> L10A["L10A Virtuous Spiral"]
    L10A --> S0
    L10B["L10B Downward Spiral"] -->|ESC bridge| L10A
    O1 --> L11["L11 Guided Ijtihad vs L11A Taqlid"]
    L11 --> I
```

See `docs/Loop_and_Stage_Guide.md` for the complete philosophical & loop specification manual, and `skills/mufakkira/references/philosophical-lenses.md` for named thinkers' positions and disagreements.

---

## Quick start (standalone Python — zero pip dependencies)

Requires **Python 3.10+** standard library only.

```bash
git clone https://github.com/CodeWithJuber/mufakkira.git
cd mufakkira

# (Recommended for offline use) Fetch & verify the 105-ayah Uthmani cache from Quran.com API:
python3 tools/build_quran_cache.py

# Run deterministic offline safety & logic self-tests (no network needed once cache is built):
python3 skills/mufakkira/scripts/mufakkira.py selftest

# Run full unittest suite (includes syllogistic moods, SAT checks, corpus bridges, live API tests):
python3 -m unittest discover -s tests -v
```

### One-shot pipeline run

```bash
python3 skills/mufakkira/scripts/mufakkira.py pipeline --payload '{
  "goal":"Evaluate a causal claim",
  "intention":"Truth over preference",
  "inputs":[{"kind":"I2_SENSE","summary":"Controlled observations","observation_method":"A/B test","tajriba_repeats":3}],
  "syntheses":[{
    "kind":"PROPOSITION","claim":"B holds",
    "ta_lif":"Combine condition A with rule A implies B","tafsil":["condition A","implication rule"],
    "bayan":"If A and A implies B then B",
    "verify":{
      "premises":["A -> B","A"],
      "prop":{"premises":["A -> B","A"],"conclusion":"B"},
      "inference_mode":"DEDUCTIVE"
    },
    "furqan":{
      "f1":{"wahy_boundary_clean":true},
      "f2":{"motive_flags":[],"muhasaba_note":"checked motive"},
      "f4":{"fruit":"tazkiya_benefit","fruit_evidence":"reduces error"}
    },
    "settle":{"test_plan":{"smallest_safe_test":"Run second independent A/B test"}}
  }]
}'
```

Every command prints JSON (`report --format markdown|mermaid` prints Markdown / Mermaid respectively). Explore parameters with:

```bash
python3 skills/mufakkira/scripts/mufakkira.py schema
```

---

## Install as a Kimi plugin (`.kplugin`)

This repository mirrors the Kimi plugin layout (`kimi.plugin.json`, `locales/`, `skills/mufakkira/`).

1. Pack with the Plugin Builder packer (`kplugin.py`) into `.kplugin`.
2. In Kimi: plugin page → **Custom** tab → **Created by me** → install/select the published version. (Publishing creates the personal plugin; installation and version selection are manual by the user.)
3. Skills load **on demand** (no `sessionStart` preload — it does not bloat every conversation's context). Trigger phrases: *"creative idea banao"*, *"decode this dream symbol"*, *"test this claim for Qat'i vs Zann"*, *"I am stuck in an overthinking loop"*, *"taqlid vs ijtihad in this tradition"*.

The plugin executes its Python engine via `python3 <SKILL_DIR>/scripts/mufakkira.py` (stdlib only; compatible with read-only FUSE skill mounts; database stored in writable workspace `.mufakkira/` or `MUFAKKIRA_DB`).

---

## Bridges & integrations

### `quran-tafsir-skill` local tafsir corpora

Plug a built tafsir corpus (e.g., from a licensed Ibn Ashur PDF import — Ibn Ashur is **not** hosted on Quran.com, and Mufakkira refuses to substitute another scholar's text under his name):

```bash
python3 skills/mufakkira/scripts/mufakkira.py tafsir --key 35:8 --corpus-jsonl /path/to/entries.jsonl
python3 skills/mufakkira/scripts/mufakkira.py tafsir --key 2:30 --corpus-db /path/to/quran_tafsir.sqlite3
```

Live Quran.com tafsir IDs verified and supported out of the box: `169` (Ibn Kathir abridged EN), `168` (Ma'arif EN), `15` (Tabari AR), `14` (Ibn Kathir AR), `90` (Qurtubi AR), `91` (Sa'di AR), `93` (Tantawi AR), `157` (Fi Zilal UR).

### Extension SDK (microkernel hook plugins)

Write a local `.py` file implementing `register()` returning `{"name", "version", "hooks": {...}}` and load with `--plugin-file` (or `--plugins-manifest`). Hooks: `intake`, `verify`, `furqan`, `settle`, `report`. See **`skills/mufakkira/references/extension-sdk.md`** for the monotonic-safety contract and working examples.

---

## Epistemic honesty & scope boundaries

- **What it proves:** That a candidate met Mufakkira's formal-proof, provenance-grade, consistency and Furqan firewall constraints. It does **not** prove metaphysical truth in itself.
- **Qur'an source:** Quran.com API v4 Uthmani text, verified with exact `verse_key` assertion and SHA-256 manifest. Translations attributed (default Saheeh International, resource 20).
- **Philosophy vs revelation:** Islamic philosophers disagree profoundly. Ibn Sina's `wahm` (estimative faculty) ≠ Fakhr al-Razi's kalam `wahm` (illusion); Ibn Arabi/Mulla Sadra's imaginal ontology ≠ naive "just imagination". Abu Bakr al-Razi's anti-taqlid empiricism is cited with an explicit heterodox-theology boundary flag; Fakhr al-Din al-Razi is a different thinker.
- **Non-fatwa:** A reasoning workflow, not a mufti. Contested legal rulings belong to qualified scholars. Hadith authenticity grades are never asserted without a verified source.

## License

MIT — see `LICENSE`. Quran Arabic text via Quran.com open API; Saheeh International translation attribution retained.
