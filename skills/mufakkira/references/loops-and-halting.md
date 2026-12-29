# Loops & Halting Playbook (`L0`–`L12`, `L11A`, `ESC`)

Loops in Mufakkira are **governed state machines**, not free-form "keep thinking" instructions. Every loop has a trigger, a valid path, an evidence/structure fingerprint rule, and an exit rule.

Inspect exact poster-verified loop texts anytime:

```bash
python3 "$MUFAKKIRA_CLI" loops --show L4
python3 "$MUFAKKIRA_CLI" loops --session S-XXXX    # current live states & counters
```

## 1. How Novelty Is Verified (Anti-Self-Deception Mechanics)

`loop` / `record_event` computes a SHA-256 fingerprint over:

- `evidence_items` (sorted unique normalized strings — use **real IDs**: new input IDs `IN5`, experiment IDs, URL/source locators, critique receipt IDs `shura:12`, artifact version hashes);
- `structural_key` (a concrete structural-change token — e.g. `"middle_term:causal_mechanism_v2"`, `"tafsil_split:cost|safety|timing"`, `"syllogism_mood:Cesare"`).

Rules enforced in code:

1. **No basis → never novel:** If `evidence_items` is empty AND `structural_key` is empty, passing `novelty_claim: true` is **overridden** (`novelty_claim_overridden: "novelty_claim_ignored_no_evidence_or_structure_basis"`), `is_new_basis=False`, and `no_novelty_streak` increments.
2. **Immediate repeat:** Same fingerprint as the immediately preceding turn → `repeat_type="immediate_repeat"`, `is_new_basis=False`.
3. **Oscillation (`A → B → A`):** Fingerprint seen in ANY earlier turn of this loop → `repeat_type="oscillation_A_to_B_to_A_repeat"`, `is_new_basis=False`. Rewording the same doubt or flipping back and forth between two positions is therefore caught automatically.
4. **Non-novelty streak and `HALT_ENFORCED`:** When `no_novelty_streak` reaches **3** — OR the loop hits its hard turn ceiling (`L0` = 5 turns; most micro-loops `L1`–`L8`, `L12` = 16 turns; `L9` open-ended outer loop has no turn-count cap while genuinely new world data arrives) — the loop status becomes **`halted`**.
5. **Halted loops are locked:** Further `loop` calls on a halted loop return `accepted: false, halted: true, halt_code: "HALT_ENFORCED"`. You cannot "think your way out" by pushing more text into a halted loop.
6. **Exit lanes from a halted (or open) loop** via `exit-loop`:
   - `TAWAQQUF` — suspend judgment (`W1`, `Q 17:36`);
   - `SMALL_AMAL` — take a concrete, small, bounded real-world action/prototype/experiment step (Iqbal: deed over endless idea);
   - `DHIKR_TAZKIYA` — heart/mirror reset (dhikr, tawba, stepping back — `Q 91:9`, `39:22`; Ghazali);
   - `SHURA` — external consultation (`Q 42:38`). **Two code checks:** `critic_id != session.author_id` AND `critic_id` must already exist in that session's `shura_records` with `is_external=1` (so run `shura-brief` → real external critic → `shura-record` first!). Also `lane="VERIFIED_CONVERGENCE"` exists for closing open (non-halted) loops that actually converged — rejected on halted loops (`CONVERGENCE_AFTER_HALT_REJECTED`).
7. **Reopening after exit (`reopen-loop`):** Requires `external_input_items` (genuinely new external evidence list). Its fingerprint must not have been used earlier in that loop (`STALE_REOPEN_INPUT` otherwise). Maximum **2 reopens per loop per session**; after that `REOPEN_CIRCUIT_BREAKER_TRIPPED` — escalate to a human decision-maker or act in the world.

> **Integrity rule for the model:** Never game novelty by minting meaningless IDs like `"new-1"`, `"new-2"` with no actual new observation. Fingerprints stop *accidental* repetition; your integrity stops *deliberate* label-laundering. Treat each `evidence_items` entry as a verifiable pointer to real material.

## 2. Loop-by-Loop Operational Guide

| Loop | Trigger | Typical CLI path inside loop | Exit condition / Halting guard |
|---|---|---|---|
| `L0` Pre-Cognitive Tazkiya | `G0` fails (closed to refutation / no shura / no intention) | `t0 --action-note ... --open-to-refutation true --open-to-shura true --hygiene-evidence [...]` | Exit when `G0` passes. Hard ceiling 5 turns / 3 non-novel — if still stuck, step away from AI chat and do real human/spiritual grounding |
| `L1` Intake–Memory Recall | Thin/ambiguous image stock for model | `recall --query "..."` (auto-logs `L1` with retrieved memory IDs) + fresh `ingest` (`I2_SENSE`) | Exit when `khayal` forms & relevant prior cases suffice. Remember `tadhakkur_warning`: recalled `ZANN` stays `ZANN` |
| `L2` Compose ↔ Decompose | Awkward composite OR Track B `D2` redesign | `synthesize` with `rework_of=C-prev` (bumps revision `C-prev_r2`), new `ta_lif`/`tafsil`, passing `terms` consistently | Exit when novel whole + clean part-integrity AND `D2` pass. Avoid equivocation: changing old `terms` definitions sets `equivocation_flag` (`L5`) |
| `L3` Articulation–Clarification | `Bayan` exposes inner gap | Improve `bayan` on reworked candidate (or external teach-back — human listener critique via `shura-record`) | Exit when external expression matches inner `maqasid` without distortion (`55:4`, `96:4`) |
| `L4` Evidence & Tajriba | Only `zann` (`17:36`), unverified khabar (`49:6`), missing middle term | `ingest` new `I2_SENSE` experiments OR `verify-input` with real `evidence_receipts` → re-`verify` (auto-closes open `L4` on verified pass). Halted `L4` → `exit-loop` → `reopen-loop` with real new data | `L4` spec rule: after 3+ cycles without new evidence → `TAWAQQUF` (hold), small `Amal` (bounded test), or `Shura` — never endless doubt |
| `L5` Mantiq / Abstraction Repair | `FAIL_MANTIQ` (`R4` invalid form, equivocation, 4 terms, contradictory premises, `SOPHISTICAL` premise) | `rework_of` candidate: split terms (`tafsil`), re-abstract (`tajrid`), build valid `syllogism` or `prop` spec → `verify` | Exit when form valid AND premises honest — if premises remain non-certain, ceiling stays `ZANN` (`O2`), never pretend burhan |
| `L6` Tadabbur Consistency & Naẓm | `FAIL_CONSISTENCY_IKHTILAF` (`R5` — `4:82` ikhtilaf with settled `O1` formal claims or macro inconsistency) | `rework_of` model or constrain scope of `O1` vs new claim formally → re-`verify` | Exit when micro-maqasid and macro-naẓm agree. If genuinely unresolved: `exit-loop` (`TAWAQQUF`/`SHURA`) and mark both bounded claims `ZANN` with explicit scope tension note |
| `L7` De-Biasing & Conscience | `F2` motive flags (`tazyin`, `hawa`, `tahrif_after_knowing`, `blind_taqlid`, `kibr`) OR `F4` incomplete fruit | `muhasaba_note` + external `shura` (`shura-brief` → fresh critic → `shura-record`) → re-run `furqan` | Exit when ego adornment stripped AND external clean Shura recorded. Never rely on self-advice alone under tazyin (`35:8` — advice rejected) |
| `L8` Ta'bir / Symbolic Decoding | Dream/symbol literalism risk or incomplete `F3` | Rework `ta_bir_note`, cross-check with waking context, bodily/emotional state, and revelation (`arbitration_note` — `37:107` fidya principle); re-run `furqan` with `literal_harm_checked=true` | Exit when decoded without naive literal harm. Never let dream bypass `F4` moral/tazkiya check. Uncertain → `TAWAQQUF` |
| `L9` Empirical Consequence (Outer) | `O2` pilot, `O3` artifact, `O4` policy released into world | Real-world outcome observations ingested as new `I2_SENSE` (`ingest` with `observation_method` + `evidence_receipts`) → `loop --loop L9 --evidence-items [outcome IDs]` | Open-ended engineering/science loop while new data arrives; halts after 3 turns of stale/no new outcome data. Update model honestly (`17:36`) rather than hiding failure |
| `L10A` Virtuous Soul Spiral (Outer) | Good deeds, dhikr/shukr, accepted advice stabilize inner clarity | `practice --kind dhikr_shukr|corrective_deed|sought_shura|advice_accepted|mujahada_truth` | Open-ended growth spiral (`20:114` *rabbi zidni ilma*; Mulla Sadra *haraka jawhariyya* as philosophical lens; Iqbal *Khudi* strengthening). Feeds polished readiness into `S0`/`G0` |
| `L10B` Vicious Spiral (Outer) | Ignored truth, rationalized sin, rejected advice (`ran` thickening `83:14`, locks `47:24`) | `practice --kind ignored_truth|rationalized_sin|advice_rejected|taqlid_without_audit` records downward trajectory | **No direct jump to `L10A`:** `practice` of UP kind is rejected (`esc_required`) until `esc` bridge completed (see below) |
| `L11` Civilizational Khilafa & Ijtihad (Outer) | Generation N heritage inherited by Generation N+1 | `synthesize` / `verify` with explicit source provenance (`I1` ayat, `tafsir` citations, prior craft heritage). Record loop events on `L11` with evidence refs | Healthy path = `Path C` Guided Ijtihad ("guided but unhampered" — Iqbal) within `33:40` finality (no new legislative wahy). See Section 4 |
| `L11A` Taqlid Stagnation Sub-loop | Blind copying of forefathers / old custom without audit (`2:170`) | Use `ingest` `I3_FITRA_HABIT --taqlid-basis` to expose taqlid flag; audit root sources via `quran` + `tafsir` | Break by moving from `taqlid` to root-cited `ijtihad` (Path C), not by rootless rejection of all heritage (Path B) |
| `L12` Doubt–Pedagogy Re-Entry | New `shubha` after yaqin, OR teaching inner knowledge to someone who lacks it | New `ingest` of objection evidence → `verify` → `furqan` → `settle` (`loop` on `L12` to track turns) | Exit when objection answered by proof or inner yaqin translated into clear `bayan`. Does not deny prior sukun — turns lived certainty into communicable proof |

## 3. The `ESC` Bridge (`L10B → ESC → L10A`) and Habituation Proxy

Model of Poster 4A (`NA_DN → NA_ES → NA_UP`): once in a downward habituation momentum (`momentum == "DOWN"`, `esc_completed == 0`), logging an UP practice is refused with `esc_required: true`. Complete the bridge first:

```bash
python3 "$MUFAKKIRA_CLI" esc \
  --session S-XXXX \
  --tawba-dhikr-note "Concrete repentance/remembrance act performed (e.g., istighfar + dhikr session, turning back from the specific wrong)" \
  --corrective-deed-note "Concrete repair deed done (or omit and pass --shura-critic-id of a real external advisor)" \
  # OR --shura-critic-id <external-id> instead of corrective-deed-note
```

Requirements enforced:
- `tawba_dhikr_note` non-empty AND (`corrective_deed_note` non-empty OR `shura_critic_id` non-empty and `!= author_id`).
- After `esc`, momentum moves to `STEADY_READY_FOR_L10A`; the next UP `practice` sets `momentum="UP"` (`L10A`).

**Mandatory framing when talking to a user:** Always quote or paraphrase the engine's disclaimer: this is a **behavioral self-audit proxy for habit direction**, NOT a measurement of a human soul, a *nafs* rank (`ammara/lawwama/mutma'inna` labels on Poster 4A are classical descriptive archetypes, not scores computed by software), divine favor, or another person's spiritual condition. Never tell a user "your heart is sealed/rusted (`ran`) because our script gave momentum=DOWN". Say instead: "Your recent recorded choices show a repeating pattern of ignoring feedback; the model flags this as a downward habit loop and suggests this concrete exit step."

## 4. `L11` / `L11A` — Three Inheritance Forks (Poster 4C)

When a user asks about tradition vs reform, taqlid vs ijtihad, cultural stagnation, or legacy code/practices inherited from predecessors, evaluate three paths explicitly:

1. **Path A — Blind `Taqlid` (`L11A`):** Copying because "ancestors/teachers did it" without checking root source or current fit (`2:170–171`). Tags as `taqlid` (`MASHHUR` cap). Stagnates inside `L11A`.
2. **Path B — Rootless Rupture (`Rootless cut-off`):** Rejecting all inherited heritage while severing connection to the revealed root (`CS1`/Wahy) and prior tested wisdom → produces rootless self-creation, repeated reinvention of errors, crisis back to root. Flag when a proposal discards proven principles purely for novelty (`13:11` change requires ethical root, not novelty worship).
3. **Path C — Guided Ijtihad (`Guided but unhampered` — Iqbal):** Requires ALL of:
   - **Root citations (`takhrij` provenance):** exact retrieved Qur'an ayat (`Q s:a` via `quran` command) and attributed tafsir/sourced precedent — never invented citations;
   - **Current context data (`tajriba` / reality inputs):** fresh `I2`/`I4` (verified) evidence about the present generation's conditions;
   - **Competence & Shura check:** review by qualified scholars/practitioners for legal-theological rulings (defer fatwa to qualified scholars — plugin is a reasoning framework, not a mufti);
   - **Fixed boundary:** `33:40` finality of prophethood — no claim of new legislative revelation.
   Output lands as `ZANN`/`QATI` according to its proof ceiling, with explicit assumptions labeled for the next generation to test and refine (`L11` progressive creation).