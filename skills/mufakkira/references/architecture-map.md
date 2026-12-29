# Architecture Map — Poster Philosophy ↔ Mufakkira Software

This file maps every component of the 4-poster Mufakkira workflow to the executable engine and clarifies **what code enforces vs what requires the model's judgment vs what only humans / reality can supply**.

## 1. Responsibility Split (Honest Boundaries)

| Layer | What executes it | Examples | What it cannot do |
|---|---|---|---|
| **Deterministic code** (`mufakkira_pkg/`) | Python functions in SQLite-backed `SessionEngine` | S0 `G0` lock; `I1` Arabic fetch only from `QuranProvider`; premise grade capping; syllogism + SAT entailment; contradiction/explosion checks; disposition ceiling; F1 hard block & O5 quarantine; loop fingerprint novelty & 3-turn HALT; `ESC` bridge; monotonic plugin guard | Cannot know metaphysical reality directly; cannot verify truth of a natural-language premise without evidence; cannot detect a soul's state |
| **LLM judgment (skill rubrics)** | Model reasoning guided by SKILL.md & `references/` | `Tafakkur` content, choosing middle term candidates, `tajrid` (abstraction), `ta_lif`/`tafsil` creative proposals, `mathal` mapping + limits, `ta'bir` interpretation drafts, `muhasaba` introspection notes, formalizing natural-language premises into `prop`/`syllogism` AST | Cannot self-certify `QATI` by saying "I am certain"; formalization errors can still exist if model formalizes the wrong proposition — hence report shows premises & form transparently |
| **External / human reality** | `shura` critic subagents or humans; empirical `tajriba` runs in the world; `Quran.com` API; local `quran-tafsir-skill` corpus | Independent criticism (`critic_id != author_id` with actual critique receipt), real experiments, real consequences (`L9`), named tafsir texts | Never fabricate receipts; never claim an imagined test was run |

## 2. Inputs (`I1`–`I5`) → `ingest` Classification

| Input | Command `--kind` | Automatic engine tags & caps | Failure / hold path |
|---|---|---|---|
| `I1` Revealed criterion (Wahy) | `I1_WAHY` + `--verse-keys` | Fetches exact Uthmani via `QuranProvider` (bundled SHA-256 cache of 105 ayat → SQLite cache → Quran.com live API). Stores only `verse_key` in DB. Grade cap `WAHY_VERIFIED` (as criterion citation). Caller `--caller-arabic` ignored with warning | Offline + not in cache → `QuranUnavailableError` (cite `Q s:a` by number only; never type Arabic from memory) |
| `I2` Empirical senses (`his`) | `I2_SENSE` + `--observation-method` | Without method: cap `ZANNI` + warning. With method + (`tajriba_repeats >= 2` or receipts): cap `TAJRIBI`. Single trial noted | Even `TAJRIBI` caps public `QATI` at `ZANN` under strict `17:36` falsafi rule unless premises enter a formal deduction with `BURHANI` premises |
| `I3` Fitra, prior nafs & habits | `I3_FITRA_HABIT` (`--taqlid-basis` if inherited custom) | `--taqlid-basis` adds `taqlid_2_170_flag` and caps `MASHHUR`; otherwise cap `MAQBUL` | `L7` tazyin/taqlid loop when `blind_taqlid` motive flag raised in F2 |
| `I4` Social khabar / reports | `I4_KHABAR` + `--evidence-json` | Unverified unless every receipt has non-empty `source_ref` (or `url`) AND `quote` (or `locator`). Unverified → `UNVERIFIED_KHABAR` memory label + `W1` tawaqquf register + `L4` loop opened. Even verified non-mutawatir report caps at `MAQBUL` (`ZANN` inference ceiling) | Using unverified `I4` as premise → `verify_status=FAIL_EVIDENCE_UNVERIFIED` → `L4` loop. Fix via `verify-input` with real receipts, then re-`verify` (converges open `L4`) |
| `I5` Inner spontaneous (dream, ilham, dafa, waswas) | `I5_INNER` | Forced `masum: false` (`NON_MASUM_INNER`, Ibn Ashur on `42:51`: non-uniform, unregulated). Grade cap `MUTAKHAYYAL`. `--masum-claim` rejected and flags `non_masum_as_law` for F1 hard-block if used as law | Symbolic interpretation must pass `F3` (`L8` loop) and `F4` fruit filter. `WASWAS` grade on premise → `FAIL_MANTIQ` |

## 3. Pre-Cognitive Gate `G0` & `T0` (`L0`)

- `G0` (`check_g0`) passes only when:
  1. `intention` is non-empty;
  2. `open_to_refutation` is `true` (willingness to let disconfirming evidence change conclusion — anti-kibr);
  3. `open_to_shura` is `true` (willingness to receive external correction — `42:38` / `35:8` safeguard).
- If `G0` fails: session is created in `S0_TAZKIYA_REQUIRED`; `ingest`, `synthesize`, `verify`, `furqan` and positive `settle` all raise `GateBlockedError`.
- Recovery: `t0` with concrete `action_note` and hygiene flags set `true` re-checks `G0`. Each `t0` logs an `L0` loop event (subject to non-novelty HALT and 5-turn ceiling — do not simulate endless "polishing" without real intention change).

## 4. Creative Workshop (`S2`–`S4`) — `recall` & `synthesize`

- `S2` internal senses (Poster 2A): `S2A` common sense (unify percepts) and `S2B` khayal (form retention) are model-schematic; `S2C` **Khayal/Hafiza memory is executable SQLite FTS5** (`recall` returns BM25-ranked items with their original `epistemic_label` intact and a `tadhakkur_warning`). `S2D` **wahm (estimative)** corresponds to premise grade `WAHM_ESTIMATE` — treated as fallible estimation (`ZANN` ceiling). See `wahm` terminology trap below.
- `synthesize` requires:
  - `ta_lif` non-empty (composition of a novel whole — Ibn Sina *mufakkira/mutakhayyila*);
  - `tafsil` of **≥2 distinct parts** (pass list or `;`-separated string — decomposition/inspection);
  - `bayan` (`55:4` articulation of inner maqasid — Ibn Ashur's `i'rab 'amma fi al-damir`; note Ibn Kathir cites al-Hasan al-Basri: *al-bayan yani al-nutq* — articulate speech; both voices shown side by side in reference notes, never merged into fake consensus);
  - `terms` dict `{term: definition}` tracked across rework revisions: if `rework_of` changes an existing term's definition without resolving it, `equivocation_flag=True` → `verify` fails `FAIL_MANTIQ` (`L5`). This catches semantic drift across creative iterations.
  - If `mathal` non-empty and `mathal_limits` empty → `unbounded_analogy=True` → Track B `D2` fails (`13:17` foam test: analogy without stated limits of resemblance is foam, not nourishing water).
  - Linked `I5_INNER` input on non-`CRAFT` candidate auto-sets `from_dream_or_symbol=True` → engages `F3` `Ta'bir` gate automatically.

## 5. Stage 5 — Dual Verification Tracks

### Track A (`PROPOSITION` mandatory) — `R1`–`R5`

- **R1 (`intent_mode`):** `tafakkur` (Form V — 17× in Qur'an, reflective pondering of signs `3:191`) is the default creative-critical mode. `intent_mode="fakkara"` (Form II — `fakkara wa-qaddara`, `74:18` scheming calculation, 1× in Qur'an) is **not** silently treated as tafakkur: engine adds `fakkara_scheming` motive flag and routes it to `F2` tazyin/pathology filter.
- **R2 (premise audit, `17:36`):** Grades from provenance capper:
  - `WAHY_VERIFIED` (engine-fetched Qur'an text as criterion citation)
  - `BURHANI` (demonstrative necessary premises — Ibn Rushd's *burhan* requires necessary premises)
  - `TAJRIBI` (empirical observation / tajriba — bounded induction ceiling)
  - `MUSHAHADA` (personal witnessed certainty — non-transferable to others as public proof)
  - `MAQBUL` (dialectical accepted) / `MASHHUR` (rhetorical common belief)
  - `MUTAKHAYYAL` (poetic/imaginative — Ibn Rushd's *takhyil* premises)
  - `ZANNI` (`17:36` conjecture) / `WAHM_ESTIMATE` (estimative judgment)
  - `SOPHISTICAL` (deceiving premise — `FAIL_MANTIQ` hard fail) / `WASWAS` (whisper — `FAIL_MANTIQ`)
- **R3/R4 (Mantiq & middle term — `logic_engine.py`):**
  - Syllogistic (`syllogism: {"p1":["A","M","P"],"p2":["A","S","M"],"c":["A","S","P"]}`): exact 8-region Venn occupancy enumeration over 256 models. Catches 4-term `quaternio terminorum`, invalid moods, illicit conversion; reports `depends_on_existential_import` (e.g. Darapti `AAI-3` valid with existential import, invalid in modern Boolean logic unless flagged). `existential_import` defaults `false` (conservative modern default).
  - Propositional (`prop: {"premises":["A -> B","A"], "conclusion":"B"}` or `premises[*].formal` + `claim_formal`): safe AST parser (JSON list `["implies","A","B"]` or infix strings `->`, `<->`, `&`, `|`, `!`, parentheses; **never `eval`**) + Tseitin CNF + DPLL SAT solver.
    - Returns `valid: true` with `premises_consistent: true`, OR `counterexample` assignment showing exactly how conclusion fails while premises hold, OR `explosion_warning: true` for contradictory premise sets (ex falso quodlibet — contradictory premises never ground `QATI`).
  - Inference modes:
    - `DEDUCTIVE` (default): formal `valid:false` → `FAIL_MANTIQ` (`L5` loop).
    - `INDUCTIVE` / `ABDUCTIVE`: explicitly non-deductive; `valid:false` is recorded as non-entailment and caps ceiling at `ZANN` (never `FAIL_MANTIQ` for non-deduction).
  - Unformalized natural-language premises (`checked:false`): `PASS_PROVISIONAL_ZANN` — ceiling `ZANN`, never `QATI`.
- **R5 (Tadabbur macro-nazm, `4:82` ikhtilaf test — Ibn Ashur's two levels):**
  - Engine checks CNF satisfiability of (`new premises + new formal conclusion + previously settled O1 formal claims`). If UNSAT → `ikhtilaf_with_known=True` → `FAIL_CONSISTENCY_IKHTILAF` → opens `L6` macro-coherence loop. Caller `macro_consistency_ok=false` also opens `L6`.
  - Model supplies `micro_maqasid_note` (purposes of details) and `macro_nazm_note` (coherence of whole system) for full two-level tadabbur.

### Track B (`SYMBOL` and `CRAFT` default; Ibn Rushd's discourse-fit guard)

- `PROPOSITION` cannot use `track="B"` alone (engine raises ValueError — truth claims cannot be proven by audience fit alone). Use `track="BOTH"` on `PROPOSITION` if audience framing matters too.
- `Track B` `verify` needs `track_b` dict:
  - `audience` (who receives it — Ibn Rushd's 3 discourses by audience: burhan for specialists, khitaba/rhetoric for general public, mathal/takhyil for imaginative formation; `29:43`)
  - `medium` (poem, prototype, lecture, calligraphy, UI, legal formula...)
  - `taswiya_note` (proportion/form coherence — `87:2-3` *khalaqa fa-sawwa*)
  - `benefit_note` or `boundary_note` (`13:17` beneficial water vs vanishing foam; stated non-literal boundaries)
  - `mathal_limits` on candidate if `mathal` used
- Passing Track B gives disposition ceiling **`TAKHYIL`** → `O3` (`12:111` *ahsana al-qasas*, parables; non-literal notice attached: "valid as mathal/takhyil/'ibra — not literal physics or legal text").

### `verify_status` Values & Consequences

| `verify_status` | Meaning | Can run `furqan`? | Can `settle` positive outputs? |
|---|---|---|---|
| `PASS_QATI_ELIGIBLE` | Formal valid proof from `WAHY_VERIFIED`/`BURHANI` consistent premises, OR `direct_text_only=true` verbatim wahy restatement | Yes | Yes → `O1` (if `kind=PROPOSITION`, not personal-only) |
| `PASS_PROVISIONAL_ZANN` | Unformalized nazar, inductive/abductive inference, or valid form from `ZANN`-capped premises (`TAJRIBI` etc.) | Yes | Yes → `O2` with `L9` test plan |
| `PASS_PERSONAL_WITNESS` | `personal_inner_only=true` + `MUSHAHADA` (with or without formal proof) | Yes | Yes → personal `QATI` inner record as `O6` (`personal_only`, `non_legislative`), never `O1` public proof |
| `PASS_TRACK_B` | Track B `D1`/`D2` passed | Yes | Yes → `O3` `TAKHYIL` (and bounded `O4` cultural practice if `khilafa_plan` given) |
| `FAIL_MANTIQ` | Invalid deductive form in `DEDUCTIVE` mode, contradictory premises, 4 terms, `SOPHISTICAL`/`WASWAS` premise, or `equivocation_flag` | Yes (to quarantine/audit) | **Blocked** (`GateBlockedError`) until reworked & re-verified; or `request_tawaqquf=true` |
| `FAIL_EVIDENCE_UNVERIFIED` | Unverified `I4_KHABAR` premise | Yes (to quarantine/audit) | **Blocked** until `verify-input` + re-verify; or `TAWAQQUF` |
| `FAIL_CONSISTENCY_IKHTILAF` | Contradiction with settled `O1` formal claims or `macro_consistency_ok=false` | Yes | **Blocked** until `L6` resolved; or `TAWAQQUF` |
| `FAIL_TRACK_B_REDESIGN` | Missing audience/taswiya/benefit or unbounded mathal | Yes | **Blocked** until Track B rework passes; or `TAWAQQUF` |
| `FAIL_PLUGIN_CHECK` | Extension plugin failed verification | Yes | **Blocked** until plugin condition resolved; or `TAWAQQUF` |

### Loop auto-closure on verified rework

When `verify` re-runs and returns a non-`FAIL*` status, linked open (non-halted) `L2/L4/L5/L6` loops for that candidate are automatically exited via `VERIFIED_CONVERGENCE`. **Halted** loops are never auto-exited — they must be explicitly closed with `exit-loop` after a real exit lane.

## 6. Stage 6 — Furqan Gates (`F1`–`F4`) + `LIM` (`firewall.py`)

| Gate | Required payload fields for PASS | Fail outcome | Loop / Terminal |
|---|---|---|---|
| **F1 Wahy Boundary (+ LIM tanzih)** | `f1: {"wahy_boundary_clean": true}` AND none of: `claims_new_wahy`, `non_masum_as_law`, `explicit_quran_conflict`, `personal_yaqin_as_legislation`, `tanzih_violation` (these are also checked on candidate flags) | **`HARD_BLOCK`** (`override_allowed: false`) — immediately emits `O5` `MARDUD` quarantine output and settles candidate as `MARDUD` | No positive exit ever for that candidate; create a genuinely new candidate addressing the boundary issue |
| **F2 Tazyin & Ego** | `motive_flags: []` (values like `tazyin`, `hawa`, `tahrif_after_knowing`, `blind_taqlid`, `kibr`, `fakkara_scheming`). If flags non-empty: requires `muhasaba_note` + **clean external Shura** (`external_shura_clean`) | `FAIL_LOOP` → `L7` via `H7` | Run blind `shura-brief` → external critic → `shura-record` (`verdict:"support"`, `blocking:false` latest) + `muhasaba_note` → re-run `furqan` |
| **F3 Ta'bir Non-Literal** | Triggered on `SYMBOL` or `from_dream_or_symbol`. Needs `f3: {"ta_bir_note": "...", "arbitration_note": "how weighed with context/revelation non-literally (37:107 fidya)", "literal_harm_checked": true}` | `FAIL_LOOP` → `L8` via `V2` | Re-decode symbol (do not act literally); re-run `furqan` with complete `f3` |
| **F4 Tazkiya & Fruit** | `f4: {"fruit": "tazkiya_benefit", "fruit_evidence": "benefit recipients & harm check"}` | `fruit="fujur_kibr_waswas"` → `FAIL_REJECT` → **HARD_BLOCK → O5**. Other missing/incomplete (`mixed_uncertain` or empty `fruit_evidence`) → `FAIL_LOOP` `L7` | For uncertain fruit: rework benefit design or `settle` with `request_tawaqquf=true` |

- `imaginal_source_layer` (`lower_soul_generated | personal_discursive | verified_revelation | unclaimed_observation`) is a **claimant-attributed interpretive tag** using Mulla Sadra's lower/higher imaginal lens — software records what you attribute; it never claims to metaphysically detect an angelic vs satanic source. Discernment rests on `F3` (non-literal arbitration) + `F4` (tazkiya fruit + external shura) + consistency with verified Wahy.
- On `furqan` `PASS`, open linked `L7`/`L8` recovery loops (non-halted) auto-close via `VERIFIED_CONVERGENCE`. Halted `L7`/`L8` loops still need explicit `exit-loop`.

## 7. Stage 7–8 & Outputs (`Y1`, `Y2`, `O1`–`O6`, plus `W1`)

- `Y1` (`Y1_confidence_label`) states exact disposition and proof type.
- `Y2_sukun_status` explicitly differentiates:
  - `QATI` sukun (`2:260` transition from `ma'alaja al-fikr` to settled yaqin — Ibn Ashur), scoped by proof type;
  - `ZANN` working equanimity **without** Qat'i certainty;
  - `TAKHYIL` symbolic/aesthetic resonance without literalist conflation;
  - Personal `mushahada` sukun marked personal and non-legislative;
  - `TAWAQQUF` conscious suspension (sukun deferred honestly rather than faked).
- Terminal outputs bucketed in `report` → `outputs_by_terminal_type`:
  - `O1_Verified_Ilm`: `QATI` propositional knowledge with proof label and premises.
  - `O2_Provisional_Zann_Hypotheses`: `ZANN` model with `open_to_test: true`, `teach_as_settled_dogma: false` and mandatory `L9_mandatory_test_plan` (fill `test_plan` fields `smallest_safe_test`, `disconfirming_evidence`, `success_criteria` on `settle` rather than leaving template text!).
  - `O3_Creative_San_a_Takhyil`: creative craft/symbol/mathal with `mathal_limits` and `non_literal_notice`.
  - `O4_Ethical_Civilizational_Order`: Khilafa action (`2:30`, `13:11` initiative). From `QATI` requires `khilafa_plan`; from `ZANN` only allowed as `pilot_only: true` bounded trial with scope/sunset (`13:11` initiative + `2:30` harm mitigation); from personal `mushahada` refused (`O4` blocked).
  - `O5_Mardud_Quarantine`: rejected/hard-blocked claims — recorded for audit only, barred from `S8` action.
  - `O6_Inner_Transformation_Non_Propositional`: dhawq/mushahada/inner state — always `non_propositional` / `not_proof_for_others`.
  - **`w1_tawaqquf_suspended_items` is separate from `O5` Mardud**: `D_M` on Poster 3 has two distinct branches — `Mardud` (rejected) and `Tawaqquf` (withheld pending evidence, loop `L4` open). The code preserves that separation.

## 8. The `wahm` Terminology Trap (`Q_WB` — Poster 3)

Never cross-cite `wahm` without naming the thinker's vocabulary:

- **Ibn Sina / Aristotelian internal senses (`S2D`):** *Wahm* (estimative faculty, `al-quwwa al-wahmiyya`) = a real natural faculty perceiving non-sensible *ma'ani* (intentions like hostility, suitability) in particular sensibles. Necessary for cognition, yet **fallible** (mistakes appearance/estimation for reality). In Mufakkira: grade `WAHM_ESTIMATE` (`ZANN` ceiling).
- **Fakhr al-Din al-Razi / Kalam usage:** *Wahm* often means illusion, delusion or mere unfounded conjecture (*wahm fasid*) as opposed to sound `nazar` and `ilm`.
- In user-facing philosophical explanations, always write e.g. "`wahm` (Ibn Sina's estimative faculty — not to be confused with Fakhr al-Razi's kalam usage of wahm as illusion)".