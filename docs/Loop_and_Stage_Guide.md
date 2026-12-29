# Quranic Creativity, Imagination & Reasoning — Complete Loop & Stage Guide

> **Companion manual to the 4-Poster Workflow Pack.** Har stage ka input, mechanism, output, fail-path aur exit condition; har loop (`L0`–`L12`, plus `L10A` / `L10B` / `L11A` sub-loops) ka trigger, exact path aur halting condition; aur har philosopher ka exact mapping — sab kuch ek reference document mein, taaki bade posters ko zoom karke bina kisi confusion ke navigate kar sakein.

---

## 0. Epistemic Discipline & Source Note (Read First)

Is pack mein chaar alag cheezein jaan-bujh kar alag rakhi gayi hain — unhe mix nahi kiya gaya:

| Layer | Kya include hai | Kaise mark kiya gaya hai |
|---|---|---|
| **1. Qur'an Arabic & Philology** | Exact Uthmani Arabic text (retrieved from Quran.com open API), root-form distinctions (`tafakkur` Form V vs `fakkara` Form II in 74:18; `tadabbur` Form V 4 human occurrences vs `yudabbiru` divine; `fa-tabayyanu` Hafs reading in 49:6; `ba'da ma 'aqaluh` in 2:75). | Nodes with `Q ...` citations and `sacred` (gold/ochre) styling. |
| **2. Tafsir Voices** | Named exegetes — **Ibn Ashur** (al-Tahrir wa'l-Tanwir: `isti'dad`, `i'rab 'amma fi al-damir` on 55:4, `khilafa` = *tasarruf* + *sann al-nizam* on 2:30, non-mas'um *ilham* on 42:51, two levels of *tadabbur*, `ma'alaja al-fikr` to `sukun` on 2:260, `tazyin` blocking advice on 35:8), **Ibn Kathir** (citing al-Hasan al-Basri: *al-bayan yani al-nutq* on 55:4 — shown alongside Ibn Ashur, not merged into fake consensus), **al-Tabari**, **Fakhr al-Razi** (tafsir + kalam). | Explicitly attributed in `Source:` meta lines. |
| **3. Philosophical Systems (Falsafa, Ishraq, Irfan, Islah)** | Ikhwan al-Safa, al-Farabi, Ibn Sina, Abu Bakr al-Razi (heterodox theology boundary explicitly flagged), Fakhr al-Din al-Razi, al-Ghazali, Ibn Rushd, Ibn Tufayl, Suhrawardi, Ibn Arabi, Mulla Sadra, Ibn Ashur, Muhammad Iqbal. | Philosopher names attached to faculty/loop claims; their inter-disagreements preserved (see Section 7 & 8). |
| **4. Engineered Synthesis / Workflow Model** | The stage pipeline (`S0`–`S8`), Dual Tracks (A & B), numbered gates, loop IDs (`L0`–`L12`), node IDs, and the **3-cycle anti-rumination halting rule** (`HALT`). These are **analytical modelling constructs** built by integrating the above sources — they are NOT claimed to be a diagram drawn by Ibn Sina or a verse-by-verse revealed flowchart. | Labeled explicitly wherever it is a modelling rule (e.g., node `HALT`: *'My synthesis of Q 17:36, 114:4-5; Ghazali, Ibn Sina'*). |

**Additional safeguards:**
- **Local corpus status:** The local `quran-tafsir-skill` database was not built (`status: not-built`) at the time of compilation, so exact Qur'anic strings and citations were retrieved directly from the Quran.com API and verified published tafsir texts rather than simulated from memory.
- **Hadith discipline:** The workflow anchors primarily on Qur'anic ayat and named thinkers' written works; no standalone hadith grading (*sahih / da'if*) is asserted anywhere in these diagrams.
- **Non-fatwa notice:** `Furqan Firewall` is a pedagogical model of epistemic and moral discernment, not a substitute for qualified scholarly legal judgment (fiqh/fatwa) on disputed rulings.

---

## 1. Pack Contents & Recommended Viewing Order

| File / Folder (inside Complete Pack ZIP) | Format | Best use |
|---|---|---|
| `Quranic_Creativity_All_4_Posters_Vector.pdf` | 4-page vector PDF (page = poster size) | **Best overall quality:** infinite zoom, sharp print (A0/plotter or tiled A3), text stays vector-crisp. |
| `PNG_HighRes/Poster_1..4_*.png` | Ultra-high-res raster PNGs (1.5x supersampled) | Quick viewing, sharing on phone/tablet, inserting into slides. Poster 1 is **8093 × 4280 px**. |
| `SVG_Vector/Poster_1..4_*.svg` | Standalone vector SVG (Fraunces, Inter, JetBrains Mono embedded as base64 woff2) | Scalable design editing (Figma, Illustrator, Inkscape) with zero font-substitution. |
| `Interactive_HTML_Zoom/Poster_1..4_*.html` | Self-contained offline HTML with pan & wheel-zoom controls | **Best desktop experience** on normal monitors: open in Chrome/Firefox, scroll to zoom at cursor, drag to pan, click `Fit` to see whole poster. Works 100% offline. |
| `Mermaid_Source/*.mmd` (8 files) | Validated Mermaid `flowchart` source | Edit stages/loops as code, render with `mmdc` or Mermaid Live Editor. All 8 validated with `@mermaid-js/mermaid-cli`. |

**Suggested reading order:**
1. **Poster 1 (Master Workflow)** — macro pipeline `I1–I5 → S0–S8 → O1–O6` plus outer loop buses `L9`, `L10A`, `L10B`, `L11`. Yeh pura master map hai.
2. **Poster 2 (Micro-Cognitive Engine)** — andar kya chal raha hai? Panel A: 5 bahari senses → 5 inner senses (and their philosophical critics) → 4 stages of intellect + Active Intellect. Panel B: creative workshop (`Ta'lif ↔ Tafsil`, `Mathal`, `Ism–Musamma`, `Bayan`) + dream/`ilham` parallel lane + `Ta'bir` calibration.
3. **Poster 3 (Furqan Firewall)** — jab koi thought, dream, argument ya artwork fail hota hai toh kahan, kyun, aur kaise recover hota hai; pathologies `P1–P4`; `wahm` terminology trap; **anti-rumination halting rule**; aur **4 epistemic dispositions** (`D_Q`, `D_Z`, `D_T`, `D_M`).
4. **Poster 4 (The Great Loops)** — 3 long-horizon loops: Panel A soul trajectory (`Ammara → Lawwama → Mutma'inna` vs `Ran` spiral + Tawba escape); Panel B knowledge lifecycle (`Question → Yaqin → Shubha re-entry`); Panel C civilizational khilafa (`Generation N → Heritage → Inheritance Fork → Generation N+1`).

---

## 2. Visual Legend (Colors, Shapes & Edge Styles)

### 2.1 Node Types (`KIND`)

| Badge / Style | Label | Fill Hex | Border / Accent Hex | Meaning |
|---|---|---|---|---|
| `sacred` | **Wahy / Revelation** | `#F6ECD4` | `#8C6219` / `#8C6219` | Rounded card with colored badge pill. |
| `input` | **Input Stream** | `#FDFBF7` | `#4A554E` / `#4A554E` | Rounded card with colored badge pill. |
| `process` | **Cognitive Process** | `#FDFBF7` | `#2E4963` / `#2E4963` | Rounded card with colored badge pill. |
| `create` | **Imagination / Synthesis** | `#FBF4E2` | `#9C6E1E` / `#8A5F18` | Rounded card with colored badge pill. |
| `gate` | **Verification Gate** | `#EEF3F8` | `#2E4963` / `#2E4963` | Chamfered diamond-cut card. |
| `heal` | **Recovery / Tazkiya** | `#EAF2EC` | `#355F4B` / `#355F4B` | Rounded card with colored badge pill. |
| `warn` | **Failure / Delusion / Quarantine** | `#FAEAE5` | `#B5412B` / `#B5412B` | Rounded card with colored badge pill. |
| `witness` | **Yaqin / Witness / Khilafa** | `#F5ECE4` | `#8A4B32` / `#8A4B32` | Rounded card with colored badge pill. |
| `state` | **Nafs / Epistemic State** | `#F2EFE8` | `#5A554A` / `#5A554A` | Rounded card with colored badge pill. |
| `bus` | **Loop Controller** | `#FDFBF7` | `#2A6274` / `#2A6274` | Rounded card with colored badge pill. |

Every node card has three reading zones:
1. **Badge pill (top):** System ID — e.g. `INPUT I1`, `STAGE S3`, `GATE G0`, `FURQAN GATE 2`, `LOOP CONTROLLER`.
2. **Title (serif Fraunces) + Body (Inter):** Plain-language function in one or two lines.
3. **Meta strip (monospace JetBrains Mono, bottom):** Exact `Q surah:ayah` anchors and/or named philosopher-tafsir attribution. This is your verification handle.

### 2.2 Edge Types (`ETYPE`)

| Key | Visual Style | Color | Meaning |
|---|---|---|---|
| `main` | Solid, Arrowhead | `#3E4E59` | Main forward flow of cognition (normal stage-to-stage handoff). |
| `pass` | Solid, Arrowhead | `#355F4B` | Verification PASSED — proceeds forward toward next gate / output. |
| `reject` | Solid, Arrowhead | `#B5412B` | Hard rejection — routed to quarantine / discard (O5 / RJ). |
| `block` | Dashed `7 4`, T-bar stop (`block`) | `#B5412B` | Hard barrier / non-negotiable stop (bar arrowhead; e.g., Wahy boundary violation). |
| `subtle` | Dashed `3 4`, Arrowhead | `#8C8477` | Secondary cross-link, supporting input or contextual conditioning link. |
| `loop` | Dashed `8 5`, Arrowhead | `#2A6274` | General epistemic / verification feedback loop (dashed teal). |
| `loop_cre` | Dashed `8 5`, Arrowhead | `#9C6E1E` | Creative micro-loop (dashed ochre/gold — imagination & composition). |
| `loop_heal` | Dashed `8 5`, Arrowhead | `#355F4B` | Recovery / healing / de-biasing loop (dashed green). |
| `loop_bad` | Dashed `9 5`, Arrowhead | `#B5412B` | Pathological / vicious / delusion loop (dashed vermilion-red — avoid or escape!). |
| `loop_civ` | Dashed `11 5 2 5`, Arrowhead | `#8C6219` | Civilizational / generational long-horizon loop (dash-dot dark gold). |

> **Important rule about red dashed (`loop_bad`) lines:** These are *causal habituation pathways* (e.g., `L10B` ran thickening), NOT recommended workflows. Follow them only to understand pathology; use `ESC` (Tawba/Dhikr escape) to break out into `UP1`/`L10A`.

---

## 3. Master Architecture: Inputs, Stages, Gates & Outputs (Poster 1)

### 3.1 The Five Inputs (`I1`–`I5`)

Har cognitive cycle 5 raw streams se shuru hota hai — lekin har stream ka epistemic status pehle se equal nahi hai:

- **`I1` — Revealed Criterion (Wahy)** `[INPUT I1]`: Qur'an as fixed standard of truth & morality; frames all other inputs. *(Source: Q 42:51, 33:40, 55:2)*
- **`I2` — Empirical Senses (His)** `[INPUT I2]`: Sam' (hearing) & Basar (sight); observing nature (afaq) and selves. *(Source: Q 16:78, 67:23, 41:53)*
- **`I3` — Fitra, Prior Nafs & Habits** `[INPUT I3]`: Innate disposition, prior knowledge and nafs state; carries taqlid habits. *(Source: Q 91:7; risk: Q 2:170)*
- **`I4` — Social Khabar / Reports** `[INPUT I4]`: News, testimony, custom from people. Arrives tagged UNVERIFIED. *(Source: Q 49:6, Q 17:36)*
- **`I5` — Inner Spontaneous Input** `[INPUT I5]`: Dreams (ru'ya/manam), sudden insight (dafa), ilham or waswas impulse. *(Source: Q 12:4, Q 91:8; Ibn Ashur 42:51)*

**Asymmetry note:** `I1` (Wahy) is the *criterion* (furqan) against which `I2`–`I5` are measured; it is not one hypothesis among equals. `I4` arrives pre-tagged **UNVERIFIED** (Q 49:6). `I5` (dreams, sudden inspiration, inner impulses) always gets tagged **non-ma'sum** unless it meets the exact Qur'anic wahy channel (Q 42:51 — for post-prophetic humans, inner inspiration is never legislative revelation).

### 3.2 The Nine Stages (`S0`–`S8`) — Full Specification

#### S0 — Pre-Cognitive Preparation (Tazkiya & Isti'dad)

- **Input:** Inputs I1-I5 plus person's current qalb/nafs condition.
- **Core Mechanism:** Cleans mirror (Ghazali), sets intention (niyya), recalls humble origin (alaq, 96:2; Bismi Rabbika, 96:1), verifies isti'dad (innate readiness gifted by God — Ibn Ashur on 55:4). Gate G0 asks whether sadr is open (39:22) or locked/rusty (47:24, 83:14).
- **Output:** Prepared receptivity entering Stage 1 channels.
- **Fail-Path & Loops:** Fail G0 -> Tazkiya & Sadr-Sharh node (T0) -> Loop L0 back to S0 until receptive.
- **Primary Sources:** Q 39:22, 47:24, 83:14, 91:9, 96:1-2 | Ghazali (mirror, Ihya), Ibn Ashur (isti'dad, 55:4), Ibn Sina (readiness of potential intellect).

#### S1 — Intake, Reception & Initial Filter

- **Input:** Sensory signals, Quranic text, social khabar, inner spontaneous images/ilham.
- **Core Mechanism:** Four distinct intake lanes: S1A empirical Nazar asking kayfa (88:17-20); S1B Iqra (jam' al-mutafarriqat — gathering scattered meanings) + Qalam writing record (96:1-5); S1C Khabar gate (49:6 fa-tabyyanu) sending unverified reports to Tawaqquf (W1); S1D inner input tagged non-mas'um (Ibn Ashur on 42:51 — non-prophet ilham is non-uniform and unregulated).
- **Output:** Tagged & partly verified perceptual/textual streams.
- **Fail-Path & Loops:** Unverified khabar -> W1 (Tawaqquf) -> Loop L4 to seek proof; never straight to belief.
- **Primary Sources:** Q 49:6, 17:36, 88:17-20, 96:1-5, 42:51, 91:8 | Ibn Ashur (2:31, 42:51, 55:4), Fakhr al-Razi (17:36), Ibn Kathir (55:4 nuṭq).

#### S2 — Integration, Imaging, Memory & Estimation

- **Input:** Streams from S1A-S1D.
- **Core Mechanism:** Common sense (hiss mushtarak) integrates 5 senses into one object (S2A). Khayal/musawwira stores spatial particular forms when stimulus is absent (S2B — Ghazali's 'psychic possession'). Wahm (S2D) estimates non-sensory ma'ani like harm/benefit in particulars (can err — flagged). Hafiza/dhakira & tadhakkur store and recall meanings & images (S2C).
- **Output:** Stable image stock in khayal and meaning stock in memory.
- **Fail-Path & Loops:** Insufficient images -> Loop L1 (recall via tadhakkur + directed re-observation in S1A).
- **Primary Sources:** Q 16:78, 67:23 | Ibn Sina (5 internal senses), Ghazali (Ihya list: hiss mushtarak, khayal, tafakkur, tadhakkur, hifz), Ibn Rushd (3 inner powers; mufakkira covers part of wahm), Ikhwan.

#### S3-S4 — Symbolic Decoding & Creative Synthesis Workshop

- **Input:** Images from S2B, ma'ani from S2D/S2C, inner symbols from S1D/S2D.
- **Core Mechanism:** Inner symbols go through Ta'bir/Ta'wil decoder (V2 — 12:6, 12:100). Main creative engine Mufakkira runs Ta'lif (compose novel whole, M1) and Tafsil (divide & inspect parts, M2). Analogical mapping Mathal maps known to unknown with zabad foam-vs-benefit filter (M3 — 13:17, 29:43). Ism-Musamma links concept to name (M4 — 2:31, Ibn Ashur). Bayan expresses inner maqasid into speech, writing or gesture (M5 — 55:4, Ibn Ashur's i'rab 'amma fi al-damir).
- **Output:** Named, articulated candidate model OR candidate symbolic/craft work.
- **Fail-Path & Loops:** Micro-loop L2 (M1<->M2 compose-decompose); Loop L3 (M5 -> M1 articulation exposes gaps).
- **Primary Sources:** Q 2:31-33, 12:6, 12:43, 12:100, 13:17, 14:24, 29:43, 55:4, 96:4 | Ibn Sina (mufakkira ta'lif/tafsil), al-Farabi (muhakat takhyiliyya — imagination imitates intelligibles via sensibles), Ikhwan (craft & language in riyadi sciences, Adam's names in Risala 23/28/31), Ibn Ashur.

#### S5 (Track A) — Rational Verification Engine (For Truth Claims)

- **Input:** Articulated truth-claims and causal/interpretive models from Bayan (M5).
- **Core Mechanism:** Tafakkur unfolds meaning & hikma (R1 — Form V, 17x; guarded against Form II fakkarа scheming, 74:18). Nazar + Tajriba audits evidence and properties (R2 — Fakhr al-Razi's non-homogeneous induction from 88:17, Ibn Sina tajriba). Qiyas burhani finds middle term (hadd awsat) and abstracts universal via tajrid & Active Intellect (R3). Mantiq gate checks form, equivocation & premise grade (R4 — Ghazali miḥakk, Ibn Rushd premise classification). Tadabbur checks micro-maqasid & macro consistency / 4:82 ikhtilaf test (R5 — Ibn Ashur's two levels).
- **Output:** Verified discursive model (tagged Qat'i or Zann) OR diagnostic failure.
- **Fail-Path & Loops:** Fail R2/R3 -> Loop L4 (more data/tajriba); Fail R4 -> Loop L5 (re-analyze & re-abstract); Fail R5 -> Loop L6 (re-compose model due to ikhtilaf).
- **Primary Sources:** Q 17:36, 4:82, 23:68 (yaddabbaru), 38:29 (li-yaddabbaru), 47:24, 74:18, 3:191, 88:17-20 | Ibn Sina, Fakhr al-Razi, Ghazali, Ibn Rushd (burhan vs jadal vs khitaba), Ibn Ashur (tadabbur).

#### Track B — Design, Symbolic & Benefit Check (For Art, Parables & Craft)

- **Input:** Symbolic works, poems, parables, craft designs and institutional forms that are NOT meant to be syllogisms.
- **Core Mechanism:** Matches medium to audience (D1 — Ibn Rushd's burhan for specialists, khitaba/takhyil for masses; avoid publicizing specialist ta'wil; Quran's mathal for all but understood by 'alimun, 29:43). Checks Taswiya (proportion), Taqdir (constraints/limits) and Hidaya (right orientation) from 87:2-3 plus 13:17 enduring-benefit filter and 3:191 non-batil purpose (D2).
- **Output:** Proportionate, purposeful creative prototype ready for Furqan.
- **Fail-Path & Loops:** Fail D2 -> Loop L2 (redesign in Ta'lif).
- **Primary Sources:** Q 87:2-3, 13:17, 3:191, 29:43, 12:111 (qisas -> 'ibra) | Ibn Rushd (imaginative premises of poetry & sophistry contrast), al-Farabi, Ikhwan (san'a imitates divine craft), Ibn Ashur (maqasid).

#### S6 — Furqan / Tamyiz Firewall (4 Non-Bypassable Gates)

- **Input:** Verified rational models from Track A AND symbolic/craft candidates from Track B (plus decoded dreams).
- **Core Mechanism:** F1 Wahy Boundary (contradicts revealed rule or claims new legislative wahy? 42:51, 33:40). F2 Tazyin & Ego Filter (evil beautified as good 35:8/15:39, distortion after knowing 2:75, blind taqlid 2:170, sophistry). F3 Ta'bir Non-Literal Safety (symbolic vs literal: Ibrahim 37:102 -> fidya 37:107 arbitration). F4 Tazkiya & Fruit (leads to tazkiya 91:9 & manfa'a 13:17 or fujur/waswas 114:4-5? Mulla Sadra lower vs higher imaginal sources).
- **Output:** Cleared candidates with clean provenance OR rejected/quarantined outputs.
- **Fail-Path & Loops:** Fail F1 -> RJ1 Hard Reject (no loop overrides!). Fail F2 -> H7 Muhasaba & Shura -> Loop L7 to S0. Fail F3 -> Loop L8 to Ta'bir V2. Fail F4 -> RJ2 Quarantine -> O5.
- **Primary Sources:** Q 42:51, 33:40, 91:8-9, 35:8, 15:39, 2:75, 2:170, 37:102-107, 12:100, 114:4-5, 42:38 (shura ref) | Ibn Ashur (42:51 non-mas'um ilham, 35:8, 37:102), Mulla Sadra (two imaginal worlds), Ghazali (muhasaba), Ibn Sina (wahm/dream audit).

#### S7 — Yaqin, Confidence Labeling & Sukun

- **Input:** Furqan-cleared candidates.
- **Core Mechanism:** Y1 attaches honest epistemic label: Qat'i/Yaqin vs Zann vs Takhyil/'Ibra. Y2 (Sukun al-Itminan) models Ibn Ashur on 2:260 — transition from ma'alaja al-fikr wa-l-nazar (effortful motion of inference) to simplicity of witnessed necessity ('ilm daruri / mushahada) where heart no longer needs to re-run inference; harmonizes with Ibn Sina's non-discursive intellection (structured by middle terms without sequential delay) and Iqbal's organically related intuition & intellect. Y3 issues confidence verdict.
- **Output:** Confidence-labeled knowledge (O1) or explicit hypothesis (O2) or inner witness state (O6).
- **Fail-Path & Loops:** Loop L12: new shubha (doubt) or need to teach others (who lack your direct yaqin) routes back to Tafakkur (R1) to build discursive burhan/bayan.
- **Primary Sources:** Q 2:260, 53:11, 20:114, 17:36 | Ibn Ashur (2:260 verbatim), Ibn Sina (mushahada & middle terms), Ghazali (inner light, Munqidh), Iqbal (intuition-thought unity).

#### S8 — Externalization into World (Amal, San'a, Bayan, Khilafa)

- **Input:** Confidence-verdicted outputs Y3 (O1 knowledge or O2 hypothesis).
- **Core Mechanism:** Three channels: E1 verbal/symbolic teaching (fitted to audience — Ibn Rushd); E2 craft/prototype (test O2 hypotheses as small reversible tajriba prototypes first — Ikhwan, Ibn Tufayl); E3 moral/institutional action (sann al-nizam and khilafa — Ibn Ashur on 2:30 — opposing fisad & bloodshed, grounded in inner change first — Iqbal on 13:11).
- **Output:** Externalized acts, artifacts, teachings and institutions entering Outputs O1-O6.
- **Fail-Path & Loops:** Flows into outer loops L9 (world consequence test), L10A/L10B (moral soul feedback) and L11 (generational inheritance).
- **Primary Sources:** Q 2:30, 2:33, 13:11, 87:2-3 | Ibn Ashur (khalifa as tasarruf & sann al-nizam, teaching progeny), Ikhwan (craft), Ibn Tufayl (Hayy ibn Yaqzan), Ibn Rushd (Faṣl al-Maqal), Iqbal ('deed rather than idea').

### 3.3 Why Two Verification Tracks? (Track A vs Track B)

Qur'an mein do tarah ki baatein hain: **propositional truth claims** (*'ilm / burhan / khabar*) aur **symbolic-figurative creations** (*mathal, tamthil, qissa, dream imagery, sina'at / craft*). Agar har shay ko syllogism se test karo toh poetry aur parables reject ho jayengi; agar har shay ko symbolism se test karo toh false scientific claims dhoka de dengi. Isliye `M5 (Bayan)` ke baad fork:

- **Track A — Rational & Empirical Proof (`R1 → R2 → R3 → R4 → R5`):** For truth claims.
  - `R1` **Tafakkur (Form V, 17× in Qur'an)** — reflective reasoning from God's signs (`3:191`); contrasted explicitly with `P1 Fakkara` (Form II, `74:18`, *fakkara wa-qaddara* — scheming calculation, 1× in Qur'an).
  - `R2` **Nazar & Tajriba + Premise Audit** (`17:36` — *la taqfu ma laisa laka bihi ilm*; Ibn Sina's middle-term hunt & demand-driven tajriba).
  - `R3` **Qiyas Burhani & Tajrid** — find the middle term (*hadd awsat*); abstract universal (*ma'na*) from particular image (Ibn Sina's stages of intellect, Poster 2A).
  - `R4` **Mantiq Gate (Ghazali's *Mihakk* / Ibn Rushd's 5 premise grades)** — form validity + premise grade; detects equivocation and sophistry. Failure triggers **L5**.
  - `R5` **Tadabbur & Nazm Macro-Check** (`4:82` *ikhtilaf* test; Ibn Ashur's two levels: details→micro-maqasid, whole system→macro coherence). Failure triggers **L6**.
- **Track B — Form, Benefit & Audience Fit (`D1 → D2`):** For art, parables, designs, and craft.
  - `D1` **Audience & Medium Fit** — Ibn Rushd's three discourses by audience (burhan for specialists, khitaba for general public, mathal/takhyil for imaginative formation) + `29:43` mathal principle.
  - `D2` **Design Gate: Taswiya, Taqdir, Hidaya** (`87:2-3` *alladhi khalaqa fa-sawwa* — proportion & form; `13:17` — foam (*zabad*) goes to waste, water beneficial for earth remains; `59:2` *i'tibar*). Failure triggers **L2** (redesign loop back to `M1 Ta'lif`).

**Crucial convergence:** Both Track A and Track B MUST pass through the **same Stage 6 Furqan Firewall (`F1–F4`)**. Neither scientific proof nor artistic beauty is exempt from moral/spiritual audit.

### 3.4 Stage 6 — The Four Non-Negotiable Furqan Gates (`F1`–`F4`)

- **`F1` — Gate 1: Wahy Boundary** `[FURQAN GATE 1]`: Violates revealed principle or claims new legislative wahy? Non-negotiable. *(Source: Q 42:51, Q 33:40; Ibn Ashur)*
- **`F2` — Gate 2: Tazyin & Ego Filter** `[FURQAN GATE 2]`: Evil beautified as good? Rationalizing after knowing? Blind ancestral custom? *(Source: Q 35:8, 15:39, 2:75, 2:170)*
- **`F3` — Gate 3: Ta'bir Non-Literal** `[FURQAN GATE 3]`: Is symbol kept symbolic (not naive literal harm)? Divine arbitration sought? *(Source: Q 37:102-107, Q 12:100)*
- **`F4` — Gate 4: Tazkiya & Fruit** `[FURQAN GATE 4]`: Fruit = tazkiya/benefit, or fujur, kibr, waswas (lower soul-images)? *(Source: Q 91:8-9, 114:4-5; Mulla Sadra)*

- `F1` fail → **Hard Block (`RJ` / `O5`)** — no override, no `ta'wil` to evade explicit revelation (Ibn Ashur & Ibn Rushd's shared boundary on *mas'um* vs *non-mas'um*).
- `F2` fail (Tazyin / Hawa / rationalization detected) → **`H7` Recovery (Muhasaba + Shura)** → **Loop L7** back to `S0B`/`G0` with cleaner intention. External critic is deliberately forced in because under *tazyin* the person rejects advice (`35:8`, Ibn Ashur).
- `F3` fail (symbol taken naively literally, or ta'wil drifts from revealed arbitration) → **`V2` / `H7` re-decoding** → **Loop L8** (`Ta'bir` calibration; `37:102–107` fidya principle — divine arbitration transforms or replaces the literal dream-interpretation).
- `F4` fail (fruit is *fujur*, ego-inflation, waswas, or destructive habit) → **`RJ` / `O5` quarantine** or **`H7` moral rework**.

### 3.5 Stage 7–8 Transition & Six Terminal Outputs (`O1`–`O6`)

`Y1` first **labels confidence honestly**: `Qat'i / Yaqin` vs `Zann` vs `Takhyil`. Then `Y2` (**Sukun al-Itminan**, `2:260`) is where discursive proof (`ma'alaja al-fikr`) settles into witnessed certainty (*'ilm nazari → sukun* — Ibn Ashur's reading of Ibrahim's request to *see* with heart's eye, not doubt of God's power). `Y2` also generates **O6** (inner tasted transformation, *dhawq* — non-propositional).

- **`O1` — Verified 'Ilm (Knowledge)** `[OUTPUT O1]`: Burhani proof or witnessed yaqin with explicit proof-type label. *(Source: Q 2:260; Ibn Sina, Ibn Ashur)*
- **`O2` — Provisional Hypothesis (Zann)** `[OUTPUT O2]`: Labeled working model; open to test; never taught as settled dogma. *(Source: Q 17:36; Fakhr al-Razi)*
- **`O3` — Creative Artifact (San'a)** `[OUTPUT O3]`: Craft, invention, poem, mathal or design; beauty anchored in benefit. *(Source: Q 87:2-3, 13:17; Ikhwan)*
- **`O4` — Ethical-Civilizational Order** `[OUTPUT O4]`: Just institutions, habits and laws; deed over mere idea (Iqbal). *(Source: Q 2:30, 13:11; Ibn Ashur, Iqbal)*
- **`O5` — Rejected / Quarantined Output** `[OUTPUT O5]`: Waswas, tazyin lies, false wahy claim or broken model: discarded/blocked. *(Source: Q 42:51, 114:4-5)*
- **`O6` — Inner Transformation (Dhawq)** `[OUTPUT O6]`: Non-propositional tasted reality; remakes the knower: awe, love, sukoon. *(Source: Q 53:11, 91:9; Ghazali, Iqbal)*

---

## 4. Complete Loop Master Table (`L0`–`L12`)

| Loop | Name | Type / Scale | Trigger | Exit Condition (Summary) |
|---|---|---|---|---|
| **L0** | Pre-Cognitive Tazkiya Loop | Inner / spiritual preparation loop | G0 fails: heart rusted (ran), locked (aqfal) or full of kibr/hawa. | Exit when sadr opens (39:22) and intention is clean. |
| **L1** | Intake–Memory Recall Loop | Perceptual & mnemonic loop | Image or meaning stock too thin or ambiguous to model problem. | Exit when khayal holds stable forms and hafiza retrieves relevant prior cases. |
| **L2** | Creative Compose–Decompose Loop (Ta'lif <-> Tafsil) | Core creativity micro-loop | New combination is awkward, lumpy or missing function (also design rework from D2). | Exit when composite has both novelty (ta'lif) and clean part-integrity (tafsil). |
| **L3** | Articulation–Clarification Loop (Ism-Bayan Feedback) | Language-cognition feedback loop | Speaking or writing the idea in Bayan exposes hidden gaps in inner ma'na. | Exit when external bayan (speech, qalam writing, gesture) matches inner maqasid without distortion. |
| **L4** | Evidence & Tajriba Loop | Epistemic / scientific verification loop | Evidence insufficient (only zann, 17:36), report unverified (49:6) or middle term missing (Ibn Sina). | Exit when premises rest on proven 'ilm and repeatable tajriba. |
| **L5** | Mantiq & Abstraction Repair Loop | Logical-form repair loop | Syllogism form invalid (equivocation, false inference) or universal abstraction contaminated by particulars. | Exit when qiyas form is valid; if premises remain non-certain, downgrade output label to Zann (O2) rather than pretend burhan. |
| **L6** | Tadabbur Consistency & Naẓm Loop | Macro-coherence loop | Macro-consistency check finds ikhtilaf (mutual contradiction, 4:82) or clash with established verified knowledge. | Exit when micro-maqasid (details' purposes) and macro-naẓm (whole system's coherence) agree. |
| **L7** | De-Biasing, Tazyin & Conscience Loop | Moral-epistemic de-biasing loop | Detection of tazyin (35:8), hawa, 2:75 rationalization, taqlid (2:170) OR self-reproach of Nafs Lawwama (75:2). | Exit when ego adornment stripped and motive passes intention audit. |
| **L8** | Ta'bir / Symbolic Decoding Loop | Symbolic-imagination calibration loop | Input or residue is a dream (ru'ya/manam), vision or parable carrying symbolic form rather than literal proposition. | Exit when symbolic meaning is decoded without naive literalism (37:102-107 fidya principle). |
| **L9** | Empirical Consequence Loop (World -> New Data) | Outer real-world feedback loop | Artifacts, prototypes or social policies (O2 tested small, O3 craft, O4 institutions) released into world produce real outcomes. | Continuous (open-ended engineering/scientific loop); each cycle must update model honestly rather than hiding failure (17:36). |
| **L10A** | Virtuous Soul Spiral (Upward Substantial Motion) | Moral-spiritual developmental spiral (compounding upward) | Good deeds + dhikr/shukr remove ran and stabilize fu'ad, lifting nafs states upward. | Open-ended growth spiral (never 'finished' in dunya — paired with 20:114 'rabbi zidni ilma'). |
| **L10B** | Vicious Soul Spiral + Tawba Escape | Negative habituation loop (compounding downward) | Ignored truth or repeated deliberate sin thickens ran and tightens locks, lowering future discernment. | No self-generated exit once qalb is sealed — needs external/divine intervention via ESC (Tawba + Dhikr + Mercy remembrance, Q 39:53 ref) which breaks into UP1/L10A; crisis (shubha/wake-up) also routes to S0. |
| **L11** | Civilizational Khilafa & Ijtihad Loop (with L11A Stagnation Sub-loop) | Generational / civilizational feedback loop | Outputs of Generation N (texts, crafts, laws, habits) sediment into heritage inherited by Generation N+1. | Open-ended across history under fixed boundary 33:40 (no new legislative wahy). |
| **L12** | Doubt–Pedagogy Re-Entry Loop (Shubha & Teaching Back) | Post-yaqin epistemic & pedagogical loop | Either a new intellectual doubt (shubha) arises after yaqin OR you must explain inner witnessed knowledge to someone who lacks it. | Exit when objection is answered by proof or inner yaqin translated into clear bayan. |

*Sub-loops explicitly drawn inside the posters:* **`L11A`** (Taqlid stagnation sub-loop on Poster 4C, where `INH → Path A → L11A` recycles sedimented heritage without root renewal until crisis forces return to Wahy `CS1`) and **`L7` conscience micro-loop** on Poster 4A (`UP2 Lawwama → UP3 Muhasaba → corrective deed`).

---

## 5. Detailed Loop Cards — Trigger, Exact Path, Exit Rule & Sources

### L0 — Pre-Cognitive Tazkiya Loop

- **Loop Class:** Inner / spiritual preparation loop
- **Trigger (When does this loop start?):** G0 fails: heart rusted (ran), locked (aqfal) or full of kibr/hawa.
- **Exact Cycle Path:** G0 (No) -> T0 Tazkiya/Sadr-Sharh -> back to S0/G0.
- **Exit / Halting Condition:** Exit when sadr opens (39:22) and intention is clean. If repeated remorse fails to change act -> go to Poster 4 moral loop (L10A via Muhasaba & corrective deed).
- **Sources (Qur'an · Tafsir · Philosophy):** Q 91:9, 39:22; Ghazali (polishing mirror).

### L1 — Intake–Memory Recall Loop

- **Loop Class:** Perceptual & mnemonic loop
- **Trigger (When does this loop start?):** Image or meaning stock too thin or ambiguous to model problem.
- **Exact Cycle Path:** S2C (Memory) -> S1A (Directed Nazar & fresh observation) -> S2A-S2C.
- **Exit / Halting Condition:** Exit when khayal holds stable forms and hafiza retrieves relevant prior cases.
- **Sources (Qur'an · Tafsir · Philosophy):** Ibn Sina (common sense, khayal, memory); Ghazali (tadhakkur vs hifz).

### L2 — Creative Compose–Decompose Loop (Ta'lif <-> Tafsil)

- **Loop Class:** Core creativity micro-loop
- **Trigger (When does this loop start?):** New combination is awkward, lumpy or missing function (also design rework from D2).
- **Exact Cycle Path:** M1 (Ta'lif) <-> M2 (Tafsil); plus D2 fail (proportion check) -> M1.
- **Exit / Halting Condition:** Exit when composite has both novelty (ta'lif) and clean part-integrity (tafsil).
- **Sources (Qur'an · Tafsir · Philosophy):** Ibn Sina / IEP (mutakhayyila/mufakkira combines & separates images to produce new images).

### L3 — Articulation–Clarification Loop (Ism-Bayan Feedback)

- **Loop Class:** Language-cognition feedback loop
- **Trigger (When does this loop start?):** Speaking or writing the idea in Bayan exposes hidden gaps in inner ma'na.
- **Exact Cycle Path:** M5 (Bayan) -> M1/M2 (re-compose/re-divide) -> M4 (Ism-Musamma check) -> M5.
- **Exit / Halting Condition:** Exit when external bayan (speech, qalam writing, gesture) matches inner maqasid without distortion.
- **Sources (Qur'an · Tafsir · Philosophy):** Q 55:4 (Bayan = i'rab 'amma fi al-damir — Ibn Ashur), Q 96:4 (qalam), Q 2:31 (Ism <-> Musamma).

### L4 — Evidence & Tajriba Loop

- **Loop Class:** Epistemic / scientific verification loop
- **Trigger (When does this loop start?):** Evidence insufficient (only zann, 17:36), report unverified (49:6) or middle term missing (Ibn Sina).
- **Exact Cycle Path:** R2/R3 (or W1 / L4 Hub LC1) -> S1A (Empirical Intake & Tajriba) / Q_OBS -> fresh evidence back to model.
- **Exit / Halting Condition:** Exit when premises rest on proven 'ilm and repeatable tajriba. HALTING RULE: after 3+ cycles with no new evidence -> Tawaqquf (suspend), small Amal, or Shura — never endless doubt.
- **Sources (Qur'an · Tafsir · Philosophy):** Q 17:36, 49:6; Ibn Sina (middle-term hunt & demand-driven tajriba), Fakhr al-Razi (ilm vs zann).

### L5 — Mantiq & Abstraction Repair Loop

- **Loop Class:** Logical-form repair loop
- **Trigger (When does this loop start?):** Syllogism form invalid (equivocation, false inference) or universal abstraction contaminated by particulars.
- **Exact Cycle Path:** R4 (Mantiq gate Fail) -> M2 (Tafsil) & tajrid (re-abstraction) -> rebuild R3.
- **Exit / Halting Condition:** Exit when qiyas form is valid; if premises remain non-certain, downgrade output label to Zann (O2) rather than pretend burhan.
- **Sources (Qur'an · Tafsir · Philosophy):** Ghazali (Mihakk al-Nazar — logic as touchstone), Ibn Sina (tajrid), Ibn Rushd (5 premise types; demonstration requires necessary premises).

### L6 — Tadabbur Consistency & Naẓm Loop

- **Loop Class:** Macro-coherence loop
- **Trigger (When does this loop start?):** Macro-consistency check finds ikhtilaf (mutual contradiction, 4:82) or clash with established verified knowledge.
- **Exact Cycle Path:** R5 (Tadabbur Fail) / LC1 (L6 branch) -> M1/H1 (re-compose model) -> full verification again.
- **Exit / Halting Condition:** Exit when micro-maqasid (details' purposes) and macro-naẓm (whole system's coherence) agree.
- **Sources (Qur'an · Tafsir · Philosophy):** Q 4:82 (law kana min 'indi ghayri Allah la-wajadu fihi ikhtilafan kathira); Ibn Ashur (tadabbur's two levels: details->maqasid & whole Quran -> source proof).

### L7 — De-Biasing, Tazyin & Conscience Loop

- **Loop Class:** Moral-epistemic de-biasing loop
- **Trigger (When does this loop start?):** Detection of tazyin (35:8), hawa, 2:75 rationalization, taqlid (2:170) OR self-reproach of Nafs Lawwama (75:2).
- **Exact Cycle Path:** F2/P1-P3 -> H7 (Muhasaba + external critic/nasih/shura) -> S0/G0; on soul level UP2 (Lawwama) -> UP3 (Muhasaba).
- **Exit / Halting Condition:** Exit when ego adornment stripped and motive passes intention audit. Note Ibn Ashur's warning on 35:8: under tazyeen people reject advice — so external shura input is deliberately forced into the loop.
- **Sources (Qur'an · Tafsir · Philosophy):** Q 35:8, 15:39, 2:75, 2:170, 75:2, 42:38 (shura); Ghazali (muhasaba), Ibn Ashur (35:8).

### L8 — Ta'bir / Symbolic Decoding Loop

- **Loop Class:** Symbolic-imagination calibration loop
- **Trigger (When does this loop start?):** Input or residue is a dream (ru'ya/manam), vision or parable carrying symbolic form rather than literal proposition.
- **Exact Cycle Path:** Dream/Symbol -> Ta'bir (V2 / D_TB / Q_TB) -> cross-check with waking context, bodily state & revelation -> ambiguous -> re-interpret; literal hazard -> F3 loops back to V2.
- **Exit / Halting Condition:** Exit when symbolic meaning is decoded without naive literalism (37:102-107 fidya principle). Never let dream bypass F4 moral/tazkiya check.
- **Sources (Qur'an · Tafsir · Philosophy):** Q 12:4, 12:6, 12:43, 12:100, 37:102-107, 48:27; Ibn Sina (ta'bir & humoral distortion in dreams), Ibn Ashur (ta'wil & ru'ya).

### L9 — Empirical Consequence Loop (World -> New Data)

- **Loop Class:** Outer real-world feedback loop
- **Trigger (When does this loop start?):** Artifacts, prototypes or social policies (O2 tested small, O3 craft, O4 institutions) released into world produce real outcomes.
- **Exact Cycle Path:** O2/O3/O4 -> World Consequence Monitor (C_L9 on Poster 1 bus) -> returns to Stage 1 (S1A) as fresh empirical input.
- **Exit / Halting Condition:** Continuous (open-ended engineering/scientific loop); each cycle must update model honestly rather than hiding failure (17:36).
- **Sources (Qur'an · Tafsir · Philosophy):** Q 17:36, 49:6, 87:2-3; Ibn Sina (tajriba), Ibn Tufayl (empirical self-learning of Hayy), Iqbal (testing ideas through deed).

### L10A — Virtuous Soul Spiral (Upward Substantial Motion)

- **Loop Class:** Moral-spiritual developmental spiral (compounding upward)
- **Trigger (When does this loop start?):** Good deeds + dhikr/shukr remove ran and stabilize fu'ad, lifting nafs states upward.
- **Exact Cycle Path:** O4/O6 -> L10A Controller (Dhikr/Shukr/Tazkiya) -> G0/S0 (polished mirror); on soul map: UP4 (Mutma'inna) -> UP1 (Mujahada/Dhikr) & -> NA0 (transforms baseline self).
- **Exit / Halting Condition:** Open-ended growth spiral (never 'finished' in dunya — paired with 20:114 'rabbi zidni ilma'). Each turn increases capacity of imagination and discernment.
- **Sources (Qur'an · Tafsir · Philosophy):** Q 3:191, 11:120, 16:78, 89:27, 12:53 -> 75:2 -> 89:27 progression; Ghazali (mirror ladder), Mulla Sadra (harakat jawhariyya — substantial motion intensifying soul), Iqbal (Khudi strengthening).

### L10B — Vicious Soul Spiral + Tawba Escape

- **Loop Class:** Negative habituation loop (compounding downward)
- **Trigger (When does this loop start?):** Ignored truth or repeated deliberate sin thickens ran and tightens locks, lowering future discernment.
- **Exact Cycle Path:** DN1 (Hawa/Tazyin) -> DN2 (Sin/2:75 distortion) -> DN3 (Ran 83:14 & Locks 47:24) -> DN4 (Rejects advice, 35:8) -> back to DN1 and degrades NC0/G0.
- **Exit / Halting Condition:** No self-generated exit once qalb is sealed — needs external/divine intervention via ESC (Tawba + Dhikr + Mercy remembrance, Q 39:53 ref) which breaks into UP1/L10A; crisis (shubha/wake-up) also routes to S0.
- **Sources (Qur'an · Tafsir · Philosophy):** Q 83:14, 47:24, 35:8, 2:75, 39:53 (ref); Ibn Ashur (35:8 closed to naseeha), Ghazali (al-Munqidh crisis-to-light & ran).

### L11 — Civilizational Khilafa & Ijtihad Loop (with L11A Stagnation Sub-loop)

- **Loop Class:** Generational / civilizational feedback loop
- **Trigger (When does this loop start?):** Outputs of Generation N (texts, crafts, laws, habits) sediment into heritage inherited by Generation N+1.
- **Exact Cycle Path:** CG1 (S0-S8 engine) -> CG2 (initiative, 13:11) -> CSED (heritage) -> INH (Inheritance Fork) -> Path A (Taqlid -> L11A stagnation loop back to CSED) / Path B (Rootless cut-off -> crisis back to Wahy CS1) / Path C (Guided Ijtihad -> Progressive Creation R_C -> L11 enriches CSED).
- **Exit / Halting Condition:** Open-ended across history under fixed boundary 33:40 (no new legislative wahy). Healthy exit condition for each generation is guided ijtihad ('guided but unhampered', Iqbal) rather than taqlid or total rupture.
- **Sources (Qur'an · Tafsir · Philosophy):** Q 2:30, 2:31, 2:170-171, 13:11, 33:40, 35:1 (ref), 52:35-36; Ibn Ashur (khilafa = teaching progeny + sann al-nizam), Iqbal (progressive creation, tajdid, guided but unhampered), Ikhwan (san'a heritage).

### L12 — Doubt–Pedagogy Re-Entry Loop (Shubha & Teaching Back)

- **Loop Class:** Post-yaqin epistemic & pedagogical loop
- **Trigger (When does this loop start?):** Either a new intellectual doubt (shubha) arises after yaqin OR you must explain inner witnessed knowledge to someone who lacks it.
- **Exact Cycle Path:** Y2 (Sukun) / Y_A/Y_B -> L12 Controller -> R1 (Tafakkur) or Q0/H1 -> builds fresh burhan & bayan -> verified conclusion.
- **Exit / Halting Condition:** Exit when objection is answered by proof or inner yaqin translated into clear bayan. Does NOT deny sukun — it turns lived certainty into communicable teaching for others (2:33 anbi'hum, 12:111 tafsil).
- **Sources (Qur'an · Tafsir · Philosophy):** Q 2:260, 2:33, 41:53, 12:111; Ibn Sina (prophet/scholar translates intellective knowledge into language & images; intellective mushahada retains middle-term structure), Iqbal (thought and intuition organically related).

---

## 6. The Anti-Rumination Halting Rule & Epistemic Dispositions (Poster 3)

### 6.1 Tafakkur vs Waswas — The Loop-Halting Protocol

Modern overthinking aur classical *waswas* ek hi cheez nahi hain, aur Qur'anic *tafakkur* ko bina halting rule ke infinite loop mein chalana khud *waswas* ban jata hai. Isliye Poster 3 mein `RUM → HALT` hard guard laga hai:

- **`RUM` — Anti-Rumination Detector** `[LOOP HALTING RULE]`: Is this Tafakkur loop (converging: new data / structure each turn) OR Waswas loop (repeating same fear without new data)? *(Source: Q 114:4-5 vs Q 3:191; Ghazali (muhasaba))*
- **`HALT` — Forced Loop Exit (Halting Rule)** `[HALT SIGNAL - EXIT LOOP]`: If loop repeats 3+ turns with NO new evidence: STOP thinking -> Tawaqquf, small Amal (deed), Dhikr or external Shura. *(Source: My synthesis of Q 17:36, 114:4-5; Ghazali, Ibn Sina)*

**Operational rule (engineering synthesis):**
1. **Convergence test:** Har turn mein kya naya aaya? Naya *data* (`L4` → S1A nazar/tajriba), naya *structure* (`L2`/`L5` → tafsil/tajrid), ya naya *perspective* (`Shura` → `REC1`)? Agar haan → yeh valid **Tafakkur** hai, jaari rakho.
2. **3-Turn No-New-Data Rule:** Agar **3+ turns** tak wahi fear, wahi premise ya wahi symbolic ambiguity bina kisi naye evidence ke repeat ho → **STOP** (`HALT`).
3. **Four exit lanes from HALT:** (a) **Tawaqquf** — judgment ko suspend karo, fake certainty force mat karo (`W1`, `17:36`); (b) **Small Amal / physical deed** — action over endless thought (Iqbal's *deed rather than idea*); (c) **Dhikr & sadr-tazkiya** — shifting heart state rather than chewing the same image (`REC2`, `91:9`); (d) **External Shura** — another person's nazar (literally breaking closed mental recursion, `42:38`).

### 6.2 Wahm Terminology Trap (`Q_WB`) — Do Not Cross-Cite!

- **`Q_WB` — Wahm Terminology Trap** `[TRANSLATION HAZARD]`: In Ibn Sina: wahm = natural sense faculty. In Fakhr al-Razi / Kalam: wahm = illusion. Never cite 'wahm' from one into the other! *(Source: Terminology cross-check)*

- **Ibn Sina / internal senses:** *Wahm* (estimative faculty) = a real, natural cognitive faculty that perceives non-sensible intentions (*ma'ani*) in particular things — e.g., sheep perceiving hostility in a wolf. It is **normal and necessary** (though fallible).
- **Fakhr al-Din al-Razi / Kalam usage:** *Wahm* frequently means **mere conjecture or illusion** (*al-wahm al-fasid*), contrasted with sound *nazar*/*'ilm* and with *tawahhum* as false imagining.
- If you mix the two dictionaries, you will read Ibn Sina's five internal senses as an illusion-generator! Always check which thinker is speaking (Poster 2A explicitly maps both vocabularies).

### 6.3 The Four Epistemic Dispositions — Where Every Claim Lands (`Q_OUT`)

- **`D_Q` — Disposition 1: Qat'i / Yaqin** `[CERTAINTY TAG]`: Valid burhan from certain premises OR witnessed yaqin (2:260). Label proof type. Caution: personal yaqin != legislation. *(Source: Q 2:260; Fakhr al-Razi, Ibn Ashur)*
- **`D_Z` — Disposition 2: Zann (Probable)** `[HYPOTHESIS TAG]`: Preponderant working model, not proof. Must go to small-scale Tajriba test (L9). *(Source: Q 17:36; Fakhr al-Razi)*
- **`D_T` — Disposition 3: Takhyil / 'Ibra** `[SYMBOLIC TAG]`: Valid as parable, symbol or moral lesson (12:111, 29:43) -- NOT literal physics. *(Source: Q 12:111, 29:43; Ibn Rushd (poetic premises))*
- **`D_M` — Disposition 4: Mardud / Tawaqquf** `[REJECT / SUSPEND TAG]`: Mardud = rejected (O5). Tawaqquf = hold judgment pending evidence (loop L4 open). *(Source: Q 17:36, 49:6; Fakhr al-Razi)*

**Key takeaway:** An output does not have to be `Qat'i` to be valuable — `Zann` is completely valid *if labeled as Zann* and sent to small-scale `Tajriba` (O2 → L9). Corruption begins only when `Zann` masquerades as `Qat'i` (the core sin of `zann` condemned in `17:36`, `53:28`).

---

## 7. Ontology of Imagination: Where Do Inner Images Come From? (Philosophical Deep-Dive)

Diagram `S2` (`Imaging & Wahm`) aur `Poster 2B (D_3)` teen different sources ko mix hone dete hain — lekin inki **metaphysical reality (haqiqat)** par philosophers ke darmiyan asli ikhtilaf hai. Yahan synthesis ke saath ikhtilaf bhi preserved hai:

### 7.1 The Peripatetic Baseline: Ibn Sina & al-Farabi (and Ghazali's Mirror)
- **Imagination is *combination* (`ta'lif`) of retained forms, not creation from nothing.** Senses receive forms → `Musawwira / Khayal` (form-imagining) preserves them briefly after object leaves → `Hafiza` (memory) stores them long-term → `Mutakhayyila / Mufakkira` (cogitative-imaginative faculty) **combines and separates** them at will to produce *new* composites (a flying horse, a city plan). That is why `52:35` / `2:30–31` contrasts human *tarkib* (composition) with God's *khalq*.
- **Al-Farabi's `Muhakat` (imitation):** Imagination imitates intelligibles *through sensible images* — e.g., representing courage by a lion, or mercy by gentle rain. `Takhyil` (creating images in others) is how a prophet-poet-legislator moves the masses without giving them syllogisms.
- **Ghazali's 5 inner senses (`Ihya`):** Explicitly names **`tafakkur`** (cogitative faculty of the heart) alongside `khayal`, `tadhakkur` (recollection), and `hifz` (memory) — a deliberate expansion over Ibn Sina's standard five (which split into common sense, form-imagery, cogitation/wahm, memory, estimation depending on school; Poster 2A shows the variant schema). Heart-as-mirror: clean mirror receives forms/images without distortion; rust (`ran`) distorts them.

### 7.2 The Ishraqi & Akbari Turn: Realms Beyond the Skull
- **Suhrawardi — `Muthul Mu'allaqa` (Suspended Images):** Rejects mechanical localization of inner senses in brain ventricles (why? because image-presence is not like a tiny statue sitting in a physical cavity — size paradox of internal perception). Proposes suspended/subsistent images in a non-spatial mode of being. Knowledge ultimately culminates in **`'ilm huduri`** (knowledge by direct presence, unmediated by an image-representative) — like seeing light itself rather than a picture of light.
- **Ibn Arabi — `Khayal` as `Barzakh` (Isthmus):** Imagination is the ontological bridge between spirit and body (gives *body* to the subtle and *spirit* to the dense). Three levels distinguished on Poster 2/3 notes:
  1. **`Khayal Mutlaq` (Absolute / Cosmic Imagination):** The entire cosmos is a self-disclosure (*tajalli*) in the divine imagination of the Real — an imaginal cosmos.
  2. **`Khayal Munfasil` (Detached / Non-Attached Imagination):** An *objective* imaginal realm with its own subsistence, encountered rather than self-produced (Qur'anic archetype: Gabriel appearing in *bashar* human form, `19:17` ref). Corbin called access to this **`imaginal` (*mundus imaginalis*)** — NOT **"merely imaginary"** (which means fantasy/delusion).
  3. **`Khayal Muttasil` (Attached / Personal Imagination):** Images tied to the individual human soul's own faculty (dreams of the night, memory, personal fantasy).
  - **Crucial discipline (`F3`, `LIM`):** `Khayal muttasil` (personal fantasy) can masquerade as `Khayal munfasil` (objective vision). Hence `Ta'bir` cross-check + `F4` tazkiya fruit-test are mandatory before treating an inner vision as real guidance. And **`Tanzih` (`LIM`, `32:17`)** forbids spatializing God inside imagination.
- **Mulla Sadra — `Wujud Dhihni` (Mental Existence) & Incorporeal Imagination:**
  - Mental beings are **real modes of existence** (`wujud dhihni`) — the soul *creates* substantial mental forms just as God creates external substantial forms, differing in **intensity/degree of being**, not in "real vs fake nothingness." Rejects the simplistic argument that mental images are mere non-existent shadows (like rainbow colors or mirror reflections which have no independent ipseity).
  - **Imagination is incorporeal:** because an image can be *larger* than the brain (or encompass the whole universe in memory), its subject of inhesion cannot be a tiny physical organ. Imagination is the **"psychic man" (*insan nafsaniyyah*)** — a bridge between corporeal man and purely intellectual man.
  - **Two Imaginal Worlds (critical for Poster 3 `P_WS` and `F4`):** (i) **Lower internal imaginal world** — soul-generated fantasies, whims, and **satanic whisperings** arising from one's own nafs; (ii) **Higher detached imaginal world** — forms emanating from higher intelligences/spiritual sources. Not every vivid inner image is holy! `F4` (fruit = tazkiya vs fujur/kibr) is how this metaphysical distinction becomes a practical workflow test.

### 7.3 Empiricist & Anti-Taqlid Counterweights (Ibn Tufayl & Abu Bakr al-Razi)
- **Ibn Tufayl (`Hayy ibn Yaqzan`):** Shows pure empirical-inductive ladder from unaided senses to metaphysical truth without prior book-learning: observe → compare similar things (*mushabaha* — analogy!) → hands-on dissection/experiment → discover soul & efficient/final causes → Necessary Being. In Poster 4B, this is `T2` inside the knowledge lifecycle: raw sense + analogy + experiment can climb a long way, even if later Revelation orients and certifies the summit.
- **Abu Bakr Muhammad ibn Zakariya al-Razi (d. ~925/930, physician-philosopher — distinct from Fakhr al-Din al-Razi):** Equal innate rational aptitude across humans (no elitist philosopher-class license to think); clinical empiricism and experiential testing even over Galen; sharp critique of blind *taqlid* of authorities. **Boundary flag (explicitly marked on Poster 2A):** Abu Bakr al-Razi's theology rejected prophetic *wahy* and affirmed five eternals — heterodox relative to Qur'anic mainstream. Workflow borrows his **anti-taqlid empirical testing spirit** (`S1C`, `L4`, `L9`) while subordinating it to **F1 Wahy Gate** and `I1`.

---

## 8. Philosopher-by-Philosopher Mapping to Stages & Loops

| Thinker | Core Contribution in This Model | Where It Lives on the Diagrams |
|---|---|---|
| **Ikhwan al-Safa (Rasā'il, 10th c.)** | Riyadi sciences foundation (language, grammar, arithmetic, prosody, crafts before falsafa); Adamic names (2:31 cited in Epistles 23, 28, 31); crafts/san'a imitate divine maker; number/proportion as order. | S1B (language/prosody input), E2 (san'a craft output), L11 (craft & science heritage), 2:30-31 keynote (tasmiya). |
| **Al-Farabi (d. 950)** | Quwwa mutakhayyila deals with sensibles and imitates intelligibles through sensible likenesses (muhakat), unlike pure intellect; prophet's supreme imagination receives intelligibles as sensory images via Active Intellect; takhyil for the multitude. | V2 & M3 (symbolic likeness & mathal translation), D1 (mass teaching via takhyil/mathal), Poster 2 P2A note (active intellect & imagination bridge). |
| **Ibn Sina (Avicenna, d. 1037)** | 5 internal senses (hiss mushtarak, khayal/musawwira, wahm estimative, mutakhayyila/mufakkira, hafiza); mufakkira's ta'lif & tafsil; wahm perceives particular ma'ani (can err); middle-term hunt (hadd awsat); demand-driven Active Intellect effluence; intellect stores no images; 4 intellect stages; tajriba & non-discursive mushahada with middle-term structure; humoral distortion in dreams -> ta'bir; Flying Man thought experiment. | S2A-S2D, M1-M2, R2-R3, Y2, L1, L2, L4, L5, L8, L9; Poster 2 P2A & P2B (entire micro-engine). |
| **Abu Bakr al-Razi (d. 925/935)** | Equal aptitude of 'aql across humans (no monopoly of truth by prophets or masters); future progress of knowledge possible; empirical critique of authorities (Shukuk 'ala Jalinūs — testing Galen); reason regulates passions moderately (al-Tibb al-Ruhani). Distinct from Quranic mainstream on wahy & five eternals — flagged as boundary tension. | S1C & S1A critical testing spirit, L4/L9 anti-taqlid empirical challenge, Poster 3 anti-authority guard (balanced against F1 Wahy gate & I1 criterion). |
| **Fakhr al-Din al-Razi (d. 1210)** | Wujub nazar; certainty requires proven premises, zann cannot ground theological yaqin; 17:36 anti-conjecture; non-homogeneous induction on 88:17 (why camel, sky, mountains, earth? -> method applies to all types) & functional co-occurrence of benefits (khawas & manafi' -> Wise Maker); wahm in Kalam = illusion (term contrast with Ibn Sina). | S1C, R2, R4, Y1 (Zann vs Qat'i labeling), Poster 2 P2A/P3 Q_WB wahm terminology box, Poster 3 Q_PREM & D_Z dispositions. |
| **Al-Ghazali (d. 1111)** | Heart as mirror (rust ran 83:14, polish by dhikr/tawba); outer eye vs blind inner heart (22:46); Ihya's 5 inner senses explicitly naming tafakkur ('cogitative faculty of the heart') alongside khayal, tadhakkur, hifz; logic as miḥakk/touchstone attacking false premises in Tahafut not syllogistic form itself; tafakkur ladder from creatures to divine names; imagination as ladder for beginners & veil if spatialized (tanzih); kashf/dhawq & Munqidh light cast into heart after crisis. | S0 & G0 & T0 (mirror polish), S2B/S2C (khayal & tadhakkur/hifz), R1 & R4 (tafakkur & miḥakk), Y2 (inner light), H7 (muhasaba), L0, L7, L10A/B, Poster 3 RUM/HALT loop-halting, Poster 4 Panel A. |
| **Ibn Rushd (d. 1198)** | Truth cannot contradict truth -> ta'wil for apparent conflict by specialists; Quran itself commands nazar & i'tibar (88:17, 59:2); 5 argument types by premises (demonstrative = necessary, dialectical = accepted, rhetorical = received, poetic = imaginative, sophistical = deceiving); burhan highest for philosopher, takhyil/khitaba needed to form masses; don't publicize esoteric ta'wil; cogitative mufakkira refines images & covers part of wahm. | S1C, R4 (premise grade & sophistry check), D1 (medium fit & audience), E1 (burhan vs khitaba vs mathal delivery), Poster 2 M_F (mufakkira refinement). |
| **Ibn Tufayl (d. 1185)** | Hayy ibn Yaqzan: isolated child progresses by observation -> analogy (mushabaha) -> empirical dissection/test -> soul -> cause -> Necessary Being; recapitulates human reason's developmental history; narrative imagination itself used to convey philosophical ascent. | S1A & R2 (empirical curiosity), E2 (hands-on test), Poster 4 Panel B T2 (Ibn Tufayl Ladder node inside knowledge lifecycle). |
| **Suhrawardi (d. 1191)** | Critiques ventricle localization & mechanical brain-impression theory; soul is one perceiver; knowledge by presence ('ilm huduri) above discursive shadow; muthul mu'allaqa (suspended images in neither place nor substrate — later systematized into independent 'alam al-mithal by commentators like Shahrazuri); uses symbolic allegory himself (al-Ghurba al-Gharbiyya: East = light/intellect, West = dark exile). | Poster 2 P2A M_S (Suhrawardi's Critique counter-model node), Poster 2 D_3 (imaginal sources), supports non-reductive dream/vision lane while L8 Ta'bir disciplines it. |
| **Ibn Arabi (d. 1240)** | Khayal as barzakh (gives body to spirit and spirit to body); 3 levels: khayal mutlaq (cosmos as self-disclosure), khayal munfasil (objective detached imaginal world — Gabriel's bashar form 19:17 ref) and khayal muttasil (attached personal faculty); Corbin's 'imaginal' (encountered, has its own life) vs 'merely imaginary' — resists Jungian psychological reduction AND resists confusing personal images with objective world; disciplined by sharia & yaqin. | Poster 1 V2 & F3/F4 (symbolic discipline), Poster 3 LIM (tanzih & epistemic boundaries on imaginal claims) & Q_WS (distinguishing waswas/private image from higher source), context note on Imagination metaphysics in Guide. |
| **Mulla Sadra (17th c.)** | Mental existence (wujud dhihni): soul creates real mental beings analogous to God's creation of substantial forms (different intensities of being, not subjective idealism); imaginative faculty itself incorporeal/incorruptible ('psychic man' bridge between corporeal & intellectual man); rejects mirror images/rainbows as detached imaginal beings; distinguishes lower internal imaginal world (soul-generated fantasies & satanic temptations) from higher detached world (from higher intellects); haraka jawhariyya (substantial motion). | F4 (source discrimination of images), L10A (soul's substantial motion upward spiral), Poster 3 P_WS (lower soul-generated images vs higher source), Poster 2 D_3 (three source mixing in dreams). |
| **Ibn Ashur / Muhammad al-Tahir ibn Ashur (d. 1973)** | 2:31 is detailed proof of human khalifa merit: taught names & articulated them ('anbi' hum'); khalifa on 2:30 = tasarruf in creatures in endless ways + sann al-nizam (order/law) + teaching progeny; 55:4 bayan = i'rab 'amma fi al-damir (expressing inner maqasid via speech/gesture/glance) gifted via isti'dad & ilham of language; tadabbur two levels (details->maqasid & whole Quran->source proof, naẓm); 2:260 from 'ilm nazari burhani through ma'alaja al-fikr to sukun of witnessed yaqin; 42:51 non-prophet ilham is non-mas'um, non-regular/unregulated; 91:8 ilham definition (without teaching/experience/reflection) & both fujur/taqwah inspired; 35:8 tazyin rejects naseeha. | S0/S1D (isti'dad & non-mas'um tag), M4-M5 (Ism-Musamma & Bayan), R5 (tadabbur micro+macro, 4:82), F1/F2/F3, Y2 (Sukun al-Itminan), E3 (khilafa & sann al-nizam), L3, L6, L7, L11 — backbone of Quranic-linguistic spine. |
| **Muhammad Iqbal (d. 1938)** | Three modes: sense-perception of nature (empirical attitude as worship), discursive thought, and intuition — 'thought and intuition are organically related', not enemies; finite Ego (Khudi) strengthens rather than dissolving; Ultimate Reality as Ultimate Ego; 'Nature is to the Divine Self as character is to the human self'; God co-worker 'provided man takes the initiative' (13:11); 'The Qur'an emphasizes deed rather than idea'; life as 'process of progressive creation' — each generation 'guided but unhampered' (ijtihad); prophet's return is creative (re-entering sweep of time to create new world of ideals) vs mystic's stay; finality of prophethood. | Y2 (intuition/witness linked to thought), E3/O4 (deed, khilafa & initiative on 13:11), L10A (Khudi strengthening), L11 & Poster 4 Panel C (guided but unhampered ijtihad, progressive creation, creative return into history within 33:40). |
| **Tafsir pillars used alongside (Ibn Kathir, Tabari/Saheeh Int.)** | Ibn Kathir on 55:4 cites al-Hasan al-Basri ('al-bayan yani al-nutq' — bayan is articulate speech, preferring this given context of teaching Qur'an pronunciation/makhraj); Quran Uthmani text from Quran.com open API (all Arabic strings verified against corpus). | M5 (Bayan primary anchor alongside Ibn Ashur's broader reading — both shown side by side as distinct tafsir voices, no false consensus). |

---

## 9. Complete Group & Node Index (Quick Lookup for Every Box on the Posters)

### P1 — MASTER WORKFLOW: QUR'ANIC CREATIVITY, IMAGINATION & REASONING

#### P1: MASTER WORKFLOW: QUR'ANIC CREATIVITY, IMAGINATION & REASONING

**Group `P_IN` — INPUTS (I1-I5)** *(Five raw sources entering the system)*

- `I1` **Revealed Criterion (Wahy)** — *Q 42:51, 33:40, 55:2*
- `I2` **Empirical Senses (His)** — *Q 16:78, 67:23, 41:53*
- `I3` **Fitra, Prior Nafs & Habits** — *Q 91:7; risk: Q 2:170*
- `I4` **Social Khabar / Reports** — *Q 49:6, Q 17:36*
- `I5` **Inner Spontaneous Input** — *Q 12:4, Q 91:8; Ibn Ashur 42:51*

**Group `P_S0` — STAGE 0: Tazkiya & Isti'dad** *(Pre-cognitive mirror preparation)*

- `S0` **Mirror Polish & Niyya** — *Q 96:2, 83:14; Ghazali, Ibn Ashur*
- `G0` **Gate: Heart Open & Ready?** — *Q 39:22 vs 47:24; Q 35:8*
- `T0` **Tazkiya & Sadr-Sharh** — *Q 91:9, Q 39:22; Ghazali*

**Group `P_S1` — STAGE 1: Intake & Tabyin** *(Reception, reading, report check)*

- `S1A` **Empirical Intake & Nazar** — *Q 88:17-20; Ibn Sina, Ibn Tufayl*
- `S1B` **Iqra & Qalam (Textual Intake)** — *Q 96:1-5*
- `S1C` **Khabar Check (Verify Report)** — *Q 49:6 (Hafs); Fakhr al-Razi*
- `S1D` **Inner Input Tagging** — *Q 42:51; Ibn Ashur 42:51*
- `W1` **Tawaqquf (Suspend Judgment)** — *Q 17:36; Fakhr al-Razi*

**Group `P_S2` — STAGE 2: Imaging & Wahm** *(Common sense, Khayal, memory, estimation)*

- `S2A` **Hiss Mushtarak (Common Sense)** — *Ibn Sina, Ghazali, Ibn Rushd*
- `S2B` **Khayal (Formative Image Store)** — *Ibn Sina, Ghazali (khayal/takhayyul)*
- `S2C` **Hafiza & Tadhakkur (Memory)** — *Ibn Sina; Ghazali (hifz vs tadhakkur)*
- `S2D` **Wahm (Estimative Faculty)** — *Ibn Sina (not Kalam 'illusion')*

**Group `P_S3` — STAGE 3-4: Creative Synthesis** *(Ta'bir, Mufakkira, Mathal, Ism, Bayan)*

- `V2` **Ta'bir / Ta'wil (Symbol Decoder)** — *Q 12:6, 12:43, 12:100; Ibn Ashur*
- `M1` **Ta'lif (Compose New Whole)** — *Ibn Sina (mufakkira); IEP*
- `M2` **Tafsil (Divide & Inspect)** — *Ibn Sina; Q 12:111 (tafsil)*
- `M3` **Mathal (Analogical Mapping)** — *Q 13:17, 14:24, 29:43*
- `M4` **Ism <-> Musamma (Naming)** — *Q 2:31-33; Ibn Ashur 2:31*
- `M5` **Bayan (Articulate Meaning)** — *Q 55:4, 96:4; Ibn Ashur, Ibn Kathir*

**Group `P_S5` — STAGE 5: Track A - Rational Proof** *(Aql, Nazar, Tajriba, Mantiq, Tadabbur)*

- `R1` **Tafakkur (Contemplative Unfold)** — *Q 3:191 (17x Form V); 74:18 warning*
- `R2` **Nazar, Tajriba & Premise Audit** — *Q 17:36; Ibn Sina, Fakhr al-Razi*
- `R3` **Qiyas Burhani & Middle Term** — *Ibn Sina (Shifa, Isharat)*
- `R4` **Gate: Mantiq & Premise Grade** — *Q 17:36; Ghazali (mihakk), Ibn Rushd*
- `R5` **Gate: Tadabbur (Micro + Macro)** — *Q 4:82, 47:24; Ibn Ashur*

**Group `P_TB` — TRACK B - Form & Benefit** *(For art, parables, craft (not syllogism))*

- `D1` **Audience & Medium Fit** — *Q 29:43; Ibn Rushd (Fasl al-Maqal)*
- `D2` **Gate: Taswiya, Taqdir, Hidaya** — *Q 87:2-3, Q 13:17, Q 3:191*

**Group `P_S6` — STAGE 6: Furqan Firewall** *(Four non-bypassable discernment gates)*

- `F1` **Gate 1: Wahy Boundary** — *Q 42:51, Q 33:40; Ibn Ashur*
- `F2` **Gate 2: Tazyin & Ego Filter** — *Q 35:8, 15:39, 2:75, 2:170*
- `F3` **Gate 3: Ta'bir Non-Literal** — *Q 37:102-107, Q 12:100*
- `F4` **Gate 4: Tazkiya & Fruit** — *Q 91:8-9, 114:4-5; Mulla Sadra*
- `H7` **Muhasaba & External Critic** — *Q 42:38 (shura), Q 35:8; Ghazali*
- `RJ1` **Hard Reject (Mardud)** — *Q 42:51, Q 33:40*
- `RJ2` **Quarantine & Neutralize** — *Q 114:4-5; Mulla Sadra*

**Group `P_S7` — STAGE 7: Yaqin & Sukun** *(Confidence label + witnessed settling)*

- `Y1` **Epistemic Status Labeling** — *Q 17:36; Fakhr al-Razi*
- `Y2` **Sukun al-Itminan (Witness)** — *Q 2:260; Ibn Ashur, Ibn Sina*
- `Y3` **Confidence Verdict** — *Q 20:114 (rabbi zidni ilma)*

**Group `P_S8` — STAGE 8: Externalization** *(Bayan, San'a, Amal / Khilafa)*

- `E1` **Teaching & Symbolic Bayan** — *Q 2:33; Ibn Rushd (3 discourses)*
- `E2` **Craft, Prototype & Tajriba** — *Q 87:2-3; Ikhwan, Ibn Tufayl*
- `E3` **Moral Action & Khilafa** — *Q 2:30; Ibn Ashur, Iqbal*

**Group `P_OUT` — TERMINAL OUTPUTS (O1-O6)** *(Classified results leaving the loop)*

- `O1` **Verified 'Ilm (Knowledge)** — *Q 2:260; Ibn Sina, Ibn Ashur*
- `O2` **Provisional Hypothesis (Zann)** — *Q 17:36; Fakhr al-Razi*
- `O3` **Creative Artifact (San'a)** — *Q 87:2-3, 13:17; Ikhwan*
- `O4` **Ethical-Civilizational Order** — *Q 2:30, 13:11; Ibn Ashur, Iqbal*
- `O5` **Rejected / Quarantined Output** — *Q 42:51, 114:4-5*
- `O6` **Inner Transformation (Dhawq)** — *Q 53:11, 91:9; Ghazali, Iqbal*

**Outer Loop Controllers on bottom bus (`G_OUTERLOOPS`):**

- **`L9` — L9 Controller: Outcome Audit (Tajriba / Muhasaba)** (feeds from `O3, O4, O2` → returns to `S1A`): Compare real consequences vs intended maqasid; did prototype work, fail, or create side-effects? *(Q 17:36, Q 49:6; Ibn Sina (tajriba), Ibn Tufayl)*
- **`L10A` — L10A Controller: Dhikr, Shukr & Tazkiya** (feeds from `O4, O6` → returns to `G0`): Polishes mirror; removes ran; stabilizes fu'ad (11:120); lifts nafs: ammara -> lawwama -> mutma'inna. *(Q 3:191, 11:120, 16:78; Mulla Sadra, Iqbal, Ghazali)*
- **`L10B` — L10B Controller: Ran Accumulation & Escape** (feeds from `F2` → returns to `S0`): If warning ignored (2:75): ran (83:14) -> locks (47:24); ESCAPE: Tawba + Dhikr breaks loop into L0/L10A! *(Q 2:75, 83:14, 47:24; Ghazali (Munqidh), Ibn Ashur)*
- **`L11` — L11 Controller: Inheritance & Ijtihad Gate** (feeds from `O1, O3, O4` → returns to `I3`): Next generation inherits texts, crafts, laws, habits. Path A: dead taqlid (2:170) OR Path B: guided ijtihad (Iqbal). *(Q 2:30, 2:31, 2:170; Ibn Ashur, Iqbal (Reconstruction))*

### P2 — MICRO-COGNITIVE ENGINE: INTERNAL SENSES, CREATIVITY & ABSTRACTION

#### P2A: Panel A - Five Internal Senses (and Their Critics) + Stages of Intellect

**Group `G_EXT` — BAHARI INPUT (5 Senses)** *(Sam', Basar and touch/taste/smell)*

- `E_S` **5 External Senses** — *Q 16:78, 67:23; Ibn Sina*

**Group `G_INT5` — FIVE INTERNAL SENSES** *(Brain-linked faculties (perish with body))*

- `I_C` **1. Hiss Mushtarak (Common Sense)** — *Ibn Sina #1; Ghazali #1; Ibn Rushd*
- `I_K` **2. Khayal / Musawwira (Imaging)** — *Ibn Sina #2; Ghazali #2; Ibn Rushd*
- `I_W` **3. Wahm (Estimative Faculty)** — *Ibn Sina #3; Ibn Rushd merges into mufakkira*
- `I_M` **4. Mufakkira / Mutakhayyila** — *Ibn Sina; Ghazali calls #3 'tafakkur'*
- `I_H` **5. Hafiza & Tadhakkur (Memory)** — *Ibn Sina #4-5; Ghazali #4-5*

**Group `G_COMP` — THREE MODELS COMPARED** *(Ibn Sina vs Ghazali (Ihya) vs Ibn Rushd)*

- `M_K` **KHAYAL (All Three Agree)** — *SEP / Marvels of the Heart*
- `M_F` **Cogitative Faculty (Labels Differ)** — *SEP Ibn Rushd; Marvels of the Heart*
- `M_S` **Suhrawardi's Critique (Ishraqi)** — *Hikmat al-Ishraq (SEP)*

**Group `G_RAT` — RATIONAL SOUL (Immateriel)** *(Nafs-e Natiqa -- stores NO images)*

- `S1` **1. 'Aql Hayulani (Potential)** — *Ibn Sina (Shifa: al-Nafs)*
- `S2` **2. 'Aql bi-l-Malaka (Habitus)** — *Ibn Sina (stages of intellect)*
- `S3` **3. 'Aql bi-l-Fi'l (Active Now)** — *Ibn Sina*
- `S4` **4. 'Aql Mustafad (Acquired)** — *Ibn Sina; SEP Ibn Sina*
- `S_NOTE` **Intellect Does NOT Store Boxes** — *SEP Ibn Sina (Gutas / Hasse)*

**Group `G_ACT` — ACTIVE INTELLECT** *(Al-'Aql al-Fa'al -- universal giver)*

- `A_I` **Al-'Aql al-Fa'al (Active Intellect)** — *Ibn Sina, al-Farabi; SEP*
- `A_T` **Tajrid (Abstraction / Stripping)** — *Ibn Sina; Ikhwan*
- `A_D` **Effluence Follows Demand** — *Shifa al-Nafs (SEP quote: demand)*

#### P2B: Panel B - Creative Workshop, Dream Decoding & Bayan Engine

**Group `W_IMG` — IMAGERY & ESTIMATION INPUT** *(Prepared material for creativity)*

- `K_IN` **Stored Images (Khayal) & Meanings** — *Ibn Sina; Ghazali*
- `WAH` **Wahm Filter (Do Not Trust Raw)** — *Ibn Sina (wahm is particular, not proof)*

**Group `W_LAB` — CREATIVE MICRO-WORKSHOP** *(Mufakkira operations + Mathal models)*

- `T_AL` **Ta'lif (Compose / Synthesize)** — *Ibn Sina: human mufakkira function*
- `T_FS` **Tafsil (Divide / Analyze)** — *Ibn Sina; Ikhwan*
- `M_4` **Four Qur'anic Mathal Patterns** — *Q 14:24, 13:17, 24:35, 2:261*
- `N_M` **Ism <-> Musamma (Naming)** — *Q 2:31; Ibn Ashur ('al-ism la yakunu illa li-musamma')*

**Group `W_DRM` — DREAM / ILHAM PARALLEL LANE** *(Non-discursive inner symbolism)*

- `D_SLP` **Sleep Quiets External Senses** — *Ibn Sina dream theory*
- `D_3` **Three Sources Mix in Images** — *Ibn Sina; Mulla Sadra (two imaginal worlds)*
- `D_TB` **Ta'bir (Interpret Before Believing)** — *Q 12:43 (ta'bir), 12:100; Ibn Sina*

**Group `W_EXP` — EXPRESSION & ABSTRACTION** *(From image to language and proof)*

- `B_EX` **Bayan (i'rab 'amma fi al-damir)** — *Q 55:4, 3:138, 75:19; Ibn Ashur, Ibn Kathir*
- `B_MID` **Middle-Term Hunt (Hadd Awsat)** — *Ibn Sina (Shifa; Isharat); SEP*
- `B_MS` **Mushahada-e Ma'qulat** — *Ibn Sina (SEP: 'middle term...present'); Iqbal*
- `B_FM` **Flying Man Proof (Imagination Used Right)** — *Ibn Sina, Shifa: al-Nafs I.1*

### P3 — FURQAN FIREWALL: FAILURE MODES, PATHOLOGIES & LOOP-HALTING RULES

#### P3: FURQAN FIREWALL: FAILURE MODES, PATHOLOGIES & LOOP-HALTING RULES

**Group `Q_IN` — ANY CANDIDATE INPUT / OUTPUT** *(Every inner or outer claim passes through)*

- `CAND` **Candidate Claim, Model or Image** — *All inputs I1-I5, all outputs of S4/S5*

**Group `Q_F1` — GATE 1: SOURCE & WAHY BOUNDARY** *(Is this revelation, report, intuition or claim of truth?)*

- `Q_SRC` **Classify Source Type First** — *Q 42:51 (modes), Q 17:36*
- `Q_KH` **A) Khabar Gate (49:6 Tabyin)** — *Q 49:6, Q 17:36*
- `Q_TB` **C) Symbol Gate (Ta'bir First)** — *Q 12:100; Q 37:102-107; Ibn Sina*
- `Q_WAH` **Wahy Boundary (Hard Non-Negotiable)** — *Q 42:51, Q 33:40; Ibn Ashur (non-mas'um)*

**Group `Q_F2` — GATE 2: PREMISES, FORm & WAHM** *(Is proof real, or imagination dressed as proof?)*

- `Q_FORM` **Mantiq Form & Equivocation Check** — *Ghazali (Mihakk al-Nazar / Mi'yar)*
- `Q_PREM` **Premise Grade Check ('Ilm vs Zann)** — *Q 17:36; Fakhr al-Razi, Ibn Sina*
- `Q_WB` **Wahm Terminology Trap** — *Terminology cross-check*

**Group `Q_F3` — GATE 3: MOTIVE & TAZYIN DETECTOR** *(The strongest inner firewall against self-deception)*

- `P_FK` **P1 - Fakkara (Scheming Mind)** — *Q 74:18-20 (only 1x Form II fakkara)*
- `P_TZ` **P2 - Tazyin (Beautified Evil)** — *Q 35:8, 15:39; Ibn Ashur on 35:8*
- `P_TR` **P3 - Tahrif After Knowing / Taqlid** — *Q 2:75 ('aqaluhu), Q 2:170*
- `P_WS` **P4 - Waswas & Lower Images** — *Q 114:4-5; Mulla Sadra (lower imaginal)*
- `G_MOT` **Master Motive & Tazkiya Gate** — *Q 91:8-9, Q 13:17*
- `LIM` **Limits of Imagination (Tanzih)** — *Q 32:17, 33:40; Ghazali, Ibn Ashur*

**Group `Q_F4` — GATE 4: TAFakkur vs WASWAS LOOP TEST** *(How to stop infinite rumination)*

- `REC1` **Recovery R1: Break Isolation** — *Q 42:38 (shura), Q 16:43; Ibn Ashur*
- `REC2` **Recovery R2: Tazkiya & Mirror Polish** — *Q 91:9, 39:22; Ghazali*
- `RUM` **Anti-Rumination Detector** — *Q 114:4-5 vs Q 3:191; Ghazali (muhasaba)*
- `HALT` **Forced Loop Exit (Halting Rule)** — *My synthesis of Q 17:36, 114:4-5; Ghazali, Ibn Sina*
- `REJ_OUT` **Route to O5 (Rejected/Quarantined)** — *Output O5 from Master Map*

**Group `Q_OUT` — EPISTEMIC DISPOSITIONS (Where a Claim Lands)** *(Four honest labels -- never fake certainty)*

- `D_Q` **Disposition 1: Qat'i / Yaqin** — *Q 2:260; Fakhr al-Razi, Ibn Ashur*
- `D_Z` **Disposition 2: Zann (Probable)** — *Q 17:36; Fakhr al-Razi*
- `D_T` **Disposition 3: Takhyil / 'Ibra** — *Q 12:111, 29:43; Ibn Rushd (poetic premises)*
- `D_M` **Disposition 4: Mardud / Tawaqquf** — *Q 17:36, 49:6; Fakhr al-Razi*

### P4 — THE GREAT LOOPS: SOUL SPIRAL, KNOWLEDGE CYCLE & CIVILIZATION

#### P4A: Panel A - Moral-Soul Trajectory Loops: Ammara -> Lawwama -> Mutma'inna vs Ran Spiral

**Group `NA_S` — STARTING CONDITION** *(Unpolished human baseline)*

- `NA0` **Nafs Ammara (Commanding Soul)** — *Q 12:53 (inna al-nafsa la-ammaratun)*

**Group `NA_C` — MORAL CROSSROADS** *(Hawa (desire) vs Tazkiya (purification))*

- `NC0` **Gate: Tazkiya or Hawa?** — *Q 91:9 vs Q 47:16 (hawa); Ibn Sina (mudabbira)*

**Group `NA_UP` — UPWARD PATH (Virtuous Spiral L10A)** *(Ammara -> Lawwama -> Mutma'inna)*

- `UP1` **Mujahada, Dhikr & 'Ilm** — *Q 3:191, Q 20:114; Ikhwan, Ghazali*
- `UP2` **Nafs Lawwama (Self-Reproach)** — *Q 75:2*
- `UP3` **Muhasaba & Corrective Deed** — *Ghazali (Ihya: muhasaba & tafakkur)*
- `UP4` **Nafs Mutma'inna (Tranquil Soul)** — *Q 89:27, Q 2:269, Q 39:22*

**Group `NA_DN` — DOWNWARD PATH (Vicious Spiral L10B)** *(Tazyin -> Sin -> Ran -> Deeper Delusion)*

- `DN1` **Obey Hawa & Tazyin** — *Q 15:39, Q 35:8*
- `DN2` **Sin or Deliberate Distortion** — *Q 2:75 (ba'da ma 'aqaluh); Q 2:30 (fasad)*
- `DN3` **Ran & Locks Accumulate** — *Q 83:14 (ran), Q 47:24 (aqfal)*
- `DN4` **Closed Against Naseeha** — *Q 35:8; Ibn Ashur on 35:8*

**Group `NA_ES` — ESCAPE HATCH (Tawba / Dhikr)** *(Only exit that breaks L10B cleanly)*

- `ES1` **Tawba, Dhikr & Mercy Remembrance** — *Q 39:53 (ref), Q 91:9; Ghazali (al-Munqidh)*

#### P4B: Panel B - Knowledge Lifecycle Loop (From Question to Yaqin and Back)

**Group `KB_Q` — QUESTION & SEARCH** *(Starting a verification cycle)*

- `Q0` **Mas'ala (Live Question)** — *Q 88:17 (kayfa), Q 3:191*
- `Q_OBS` **Directed Observation** — *Q 41:53 (afaq & anfus); Fakhr al-Razi 88:17*

**Group `KB_H` — HYPOTHESIS & PROOF** *(Model building and syllogism)*

- `H1` **Hypothesis / Model (Tagged Zann)** — *Q 29:43; Ibn Sina (mufakkira)*
- `H2` **Burhan & Middle Term** — *Ibn Sina; Fakhr al-Razi*
- `H3` **Gate: Mantiq & 4:82 Coherence** — *Q 4:82, Q 17:36; Ghazali, Ibn Ashur*

**Group `KB_T` — EMPIRICAL & WITNESS TEST** *(Tajriba and demonstration)*

- `T1` **Tajriba (Experiment / Trial)** — *Ibn Sina (tajriba), Ibn Tufayl, Fakhr al-Razi*
- `T2` **Ibn Tufayl Ladder (Reference)** — *Hayy ibn Yaqzan (Islamic Philosophy A-Z)*
- `T3` **Gate: Outcome Matches?** — *Q 17:36, Q 49:6*

**Group `KB_Y` — CONSOLIDATION** *(Yaqin and Sukun outcomes)*

- `Y_A` **Burhani Yaqin (O1 Knowledge)** — *Q 17:36 ('ilm); Fakhr al-Razi*
- `Y_B` **Sukun al-Itminan (O6 / O1)** — *Q 2:260; Ibn Ashur 2:260 (verbatim)*

**Group `KB_C` — LOOP CONTROLLERS** *(Evidence loop L4 & Shubha loop L12)*

- `LC1` **L4 Evidence Loop Hub** — *Q 17:36, 49:6; Ibn Sina*
- `LC2` **L12 Shubha & Pedagogy Hub** — *Q 41:53, Q 12:111; Ibn Sina, Iqbal*
- `LC3` **Tawaqquf Circuit Breaker** — *Q 17:36; anti-rumination synthesis*

#### P4C: Panel C - Civilizational Khilafa Loop (Generation N -> Inheritance -> Generation N+1)

**Group `CV_SRC` — FIXED SOURCE & BOUNDARY** *(What never changes across centuries)*

- `CS1` **Wahy & Fitra Seed** — *Q 42:51, Q 2:31; Ibn Ashur*
- `CS2` **Finality of Prophethood** — *Q 33:40; Ibn Ashur, Iqbal*

**Group `CV_GEN` — GENERATION N** *(Living workflow in a specific era)*

- `CG1` **Generation N Runs S0-S8** — *Master Poster 1 workflow engine*
- `CG2` **Inner Initiative Condition** — *Q 13:11; Iqbal (Reconstruction)*

**Group `CV_SED` — CULTURAL SEDIMENTATION** *(What gets handed down)*

- `CSED` **What Sediments into Heritage** — *Q 2:30 (tarkiz -> naql); Ibn Ashur 2:30*

**Group `CV_FORK` — INHERITANCE FORK (Generation N+1)** *(Three ways a civilization inherits)*

- `INH` **Inheritance Gate (N+1)** — *Iqbal: 'guided but unhampered'*

**Group `CV_TR` — THREE TRAJECTORIES** *(Where each inheritance path leads)*

- `T_A` **Path A: Dead Taqlid** — *Q 2:170-171 (shepherd-cry mathal)*
- `T_B` **Path B: Rootless Self-Creation** — *Q 52:35-36, Q 2:30 (fasad risk)*
- `T_C` **Path C: Guided Ijtihad & Tajdid** — *Q 4:59 (ref) / maqasid; Ibn Ashur, Iqbal*
- `R_A` **Trajectory A: Stagnation Loop** — *Q 2:171 (na'iq mathal)*
- `R_B` **Trajectory B: Fasad & Crisis** — *Q 2:30 (ifsad), Q 30:41 (fasad ref)*
- `R_C` **Trajectory C: Progressive Creation** — *Q 35:1 (yazidu fi al-khalq ref); Iqbal*

---

## 10. Editing & Re-rendering the Mermaid Source Files

Pack ke `Mermaid_Source/` folder mein 8 `.mmd` files hain, sab `mermaid-cli` (`mmdc`) se validated:

- `Chat_Master_Simple.mmd` — compact, mobile-friendly master overview (chat mein bhi inline render hota hai).
- `Poster_1_Master.mmd` — full Poster 1 flow (49 nodes, all loops, Track A & B, Furqan gates, outer loop controllers).
- `Poster_2A_Internal_Senses.mmd`, `Poster_2B_Creative_Workshop.mmd` — Poster 2 ke dono panels.
- `Poster_3_Furqan_Firewall.mmd` — Poster 3 firewall + pathologies + dispositions.
- `Poster_4A_Soul_Spiral.mmd`, `Poster_4B_Knowledge_Lifecycle.mmd`, `Poster_4C_Civilizational_Khilafa.mmd` — Poster 4 ke teen panels.

**Local render command:**

```bash
# npm i -g @mermaid-js/mermaid-cli
mmdc -i Poster_1_Master.mmd -o Poster_1.svg -b transparent -p puppeteer.json
```

(`puppeteer.json` pack mein included hai — Linux sandbox/server par Chromium `--no-sandbox` flag ke saath chalane ke liye. Desktop par aam taur par `-p puppeteer.json` ki zaroorat nahi padti.)

**Mermaid v11 syntax rule (jo error aata hai uska fix):** Labeled dotted edges hamesha canonical form mein likhein:
- Sahi: `A -.->|"L2: re-compose"| B`
- Sahi solid: `A -->|"Pass"| B` (ya `A -- "Pass" --> B`)
- Galat (lexer error deta hai): `A -. "label" -.-> B` ya `A -- "label" -.->`

**Note on two diagram geometries:** The high-res posters (SVG/PNG/PDF) use a **custom deterministic orthogonal layout & A* router** designed for dense parallel columns and zero-crossing outer loop buses. Mermaid files use Mermaid's own auto-layout engine (`dagre`), so node positions differ from the posters — content, node IDs and loop topology match.
