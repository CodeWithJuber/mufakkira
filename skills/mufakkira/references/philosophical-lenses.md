# Philosophical Lenses — Who Says What (Preserve Disagreements, Never Invent Consensus)

Use this reference when explaining *why* a stage or loop works philosophically, or when the user names a thinker. Run `python3 "$MUFAKKIRA_CLI" philosophers [--name ...]` for the structured table mapping each thinker to workflow nodes.

**Golden rule:** These thinkers disagree deeply with one another on metaphysics, revelation, and the status of imagination. Present their views as **distinct positions** ("For Ibn Sina..., whereas Suhrawardi..., and Mulla Sadra later reframes..."), and label Qur'an verses separately from tafsir and from philosophy.

## 1. Peripatetic & Early Rationalist Lenses (Faculties, Premises & Tajriba)

### Ibn Sina (Avicenna, d. 1037)
- **Internal senses (Poster 2A):** Common sense (*hiss mushtarak*) unifies five outer percepts → form-imagining (*musawwira / khayal*) retains forms when objects are absent → **estimative faculty (`wahm`)** perceives non-sensible *ma'ani* (intentions like harm/benefit — e.g., sheep flees wolf) → memory (*hafiza*) stores meanings/estimations → **cogitative-combining faculty (`mutakhayyila` / `mufakkira`)** combines and separates retained images to produce **new** composites. This is the model's core mechanism for human creativity (`Ta'lif` ↔ `Tafsil`).
- **Four stages of intellect:** material/potential intellect (*'aql hayulani*) → habitual/dispositional intellect (*bi-l-malaka*) → actualized intellect (*bi-l-fi'l*) → acquired intellect (*mustafad*). **Active Intellect** (*al-'aql al-fa''al*) bestows intelligible forms from above — in Ibn Sina's emanationist cosmology, not a human power to create ex nihilo.
- **Middle-term hunt & tajriba:** Syllogistic demonstration requires finding the middle term (*hadd awsat*); *tajriba* (controlled experience yielding knowledge of causal concomitance, more than raw sense perception) supplies universals with causal grounding.
- **`Wahm` warning:** For Ibn Sina `wahm` is a **natural sense faculty**, NOT mere illusion (contrast Fakhr al-Razi — Section 2). Use `WAHM_ESTIMATE` premise grade for estimative leaps.
- **Dreams (`Ta'bir`):** Dreams arise from imaginative faculty freed from outer senses during sleep, influenced by humoral states AND spiritual/intelligible impressions; `ta'bir` requires knowing humoral distortion so bodily dreams are not mistaken for spiritual ones (supports `F3` cross-check + humoral/context note).

### al-Farabi (d. 950)
- **`Muhakat` (imitation) & `Takhyil`:** Imagination imitates intelligibles and moral states *through sensible images* (courage via lion, generosity via flowing spring). Philosophical truths can be represented poetically/religiously for cities and peoples without syllogistic proof.
- **Craft & political imagination:** *Takhyil* shapes character and moves masses toward virtue — useful at `D1` (audience & medium fit) and `Track B`. Distinguish **exact mimesis** (imitation of intelligible form) from **distant imitation** (embellished imagery far from truth — why `F4` fruit check still governs poetic beauty).

### Ikhwan al-Safa (Brethren of Purity, 10th c.)
- **Hierarchy of sciences & crafts:** Linguistic/grammatical and mathematical (riyadi) sciences precede metaphysical ones (prosody, grammar, number, proportion as preparation for reason). Names taught to Adam (`2:31`) cited in their epistles as foundation of conceptual order.
- **Crafts (`san'a`) imitate the divine artificer:** Human artisans imitate the Maker's crafting wisdom by shaping matter according to proportions — supports `CRAFT`/`O3` (`San'a`) and `Track B` `taswiya` (proportion) and `L11` craft heritage. Their cosmology blends Neoplatonic/Pythagorean emanation — present as their philosophical system, not identical to kalam theology.

### Ibn Tufayl (`Hayy ibn Yaqzan`, d. 1185)
- **Autonomous empirical-inductive ladder:** An isolated child on an island climbs from sensation → comparison/analogy (*mushabaha* — similarity mapping!) → dissection/hands-on test → understanding animal soul & human soul → necessity of a First Cause / Necessary Being.
- **Narrative imagination as vehicle:** Uses a fictional story itself to convey philosophical ascent — proof that `mathal`/`takhyil` (`Track B`) can carry genuine philosophical cognition, while at the summit discursive analogy alone needs experiential/intuitive crossing.

## 2. The Two al-Razis — Strictly Distinguish!

### Abu Bakr Muhammad ibn Zakariya al-Razi (Rhazes, physician-philosopher, d. ~925/930)
- **Equal rational aptitude & anti-taqlid empiricism:** Humans share basic rational capacity; no philosopher-priest monopoly on truth; empirical clinical testing even against Galen; critique of blind imitation of authorities.
- **Boundary flag (MANDATORY whenever discussing him):** His theology rejected prophetic *wahy* as unnecessary and held **five eternals** — **heterodox relative to Qur'anic mainstream**. Mufakkira borrows his **anti-taqlid clinical testing spirit** (`L4`/`L9`, `49:6` evidence discipline), never his anti-wahy theology — `F1` Wahy Gate and `I1` criterion remain supreme. Contrast with Fakhr al-Din al-Razi below — they are **two different people, ~270 years apart**.

### Fakhr al-Din al-Razi (Maturidi-Shafi'i theologian & exegete, d. 1210)
- **Wujub al-nazar & strict `'ilm` vs `zann`:** Certain theological knowledge requires proven premises; `zann` (conjecture) cannot ground theological certainty. His emphasis on `17:36` (*la taqfu ma laisa laka bihi ilm*) is a backbone of `R2` premise audit and `QATI` ceiling conservatism.
- **Non-homogeneous induction on `88:17`:** When arguing from created things (camel, sky, mountains, earth) to their Maker, premises drawn from heterogeneous kinds cannot be generalized from just one type; examine diverse types and their functional co-occurrence of benefits (*khawas* and *manafi'*) pointing to a Wise Maker. Supports `R5` macro-`nazm` and non-cherry-picked induction.
- **Kalam `wahm` = illusion/conjecture:** Contrasts with Ibn Sina's estimative faculty (see `wahm` trap).

## 3. al-Ghazali (d. 1111) — Mirror, Touchstone & Tazkiya Ladder

- **Heart as mirror:** Rust (`ran`, `83:14`) and veils distort reflected forms; dhikr, tawba and polishing (`91:9`, `39:22`) clear the mirror — basis of `S0`/`G0`/`T0` and `L0`.
- **Outer eye vs inner eye (`22:46`):** Physical sight is common; inner sight of heart is the locus of real discernment.
- **Five inner senses in `Ihya` (explicitly includes `tafakkur`):** Ghazali's schema explicitly names *tafakkur* ("cogitative faculty of the heart") alongside *khayal*, *tadhakkur* (recollection of stored meanings/images) and *hifz* (retention/memory) — note `tadhakkur` vs `hifz` distinction behind `memory.py`'s recall vs storage. This differs slightly from textbook Avicennian lists — show it as Ghazali's own schema on Poster 2A.
- **Logic as `miḥakk` / touchstone (`Mihakk al-Nazar`):** In *Tahafut al-Falasifa*, Ghazali attacks false **premises** and metaphysical overreach rather than syllogistic form itself — hence `R4` checks both **form** AND **premise grade** together.
- **Imagination as ladder and veil:** Beginners ascend from sensible images to divine names (creative `mathal` ladder), but spatializing/divinizing images becomes a veil — `LIM` tanzih check (`32:17`).
- **`Muhasaba` & `kashf`/`dhawq`:** Moral self-audit (`H7`, `F2` `muhasaba_note`) and tasted inner knowledge (`O6` — real to the knower, not transferable demonstrative proof to others). Crisis-to-light in *al-Munqidh min al-Dalal* parallels `L10B → ESC` turning back toward light.

## 4. Ibn Rushd (Averroes, d. 1198) — Premise Grades, Audience Discourses & `Ta'wil` Boundary

- **Truth cannot contradict truth:** Apparent conflict between revealed text and demonstrated truth is resolved by **`ta'wil`** — but proper interpretive methodology belongs to specialists in demonstration; **do not publicize esoteric `ta'wil` to the masses** where it would strip scripture of moral formation. In workflow: `F1` boundary + audience-appropriate `D1`/`Bayan` (`Track B` vs `Track A`).
- **Five premise types by argumentative art:**
  1. **Demonstrative (`burhani`):** necessary, certain premises → `QATI` candidate (`BURHANI` grade).
  2. **Dialectical (`jadali`):** widely accepted premises → `MAQBUL` (`ZANN` ceiling).
  3. **Rhetorical (`khitabi`):** commonly received/persuasive premises → `MASHHUR` (`ZANN` ceiling).
  4. **Poetic (`shi'ri`):** imaginative premises (`takhyil`) → `MUTAKHAYYAL` (`TAKHYIL` via Track B — imaginative persuasion is a real craft, never mathematical proof).
  5. **Sophistical (`safsati`):** deceiving/fallacious premises → `SOPHISTICAL` (engine `FAIL_MANTIQ` hard fail).
- **Three discourses matched to audiences (`D1`):** demonstrative for philosophers/specialists, dialectical/rhetorical for the educated public, parabolic/poetic (`mathal`) for formation of the many. One mode does not fit all minds.
- **Cogitative faculty (`mufakkira`):** Ibn Rushd emphasizes refinement of images (`tahdhib`/`tajrid` of sensibles) and notes interplay with `wahm` — complements `M2 Tafsil` / `R3 tajrid`.

## 5. Ishraqi & Akbari Imaginal Metaphysics (Do Not Collapse into "Just Psychology")

### Suhrawardi (Shaykh al-Ishraq, d. 1191)
- **Critique of ventricle localization:** Rejects mechanical theory that inner senses are little impressions stamped into brain cavities (size/localization paradoxes of an image containing a whole landscape). Soul is one perceiver using organs, not a bundle of separate mini-boxes (`M_S` counter-model on Poster 2A).
- **`Muthul mu'allaqa` (suspended images):** Images subsisting in a mode that is neither ordinary spatial place nor material substrate — later commentators (e.g., Shahrazuri) develop independent *'alam al-mithal* language from such themes.
- **`'Ilm huduri` (knowledge by presence):** Direct unmediated self-presence/knowledge above discursive shadow-images — related to `Y2`/`O6` non-discursive dimension, while remaining philosophically distinct from Sunni Ash'ari definitions of *ilm*.
- **Symbolic allegory:** Suhrawardi himself writes visionary allegory (e.g., *al-Ghurba al-Gharbiyya* — West as dark exile, East as orient of light/intellect) — validates symbolic narrative as philosophical language that `L8`/`F3` must decode symbolically, never flatly literalize.

### Ibn Arabi (Shaykh al-Akbar, d. 1240)
- **`Khayal` as `Barzakh` (isthmus):** Imagination mediates spirit and body — gives *form/body* to the subtle spiritual and *spirit/meaning* to the dense material. Without barzakh, pure abstract intellect and raw matter cannot meet.
- **Three levels of `khayal` (keep distinct!):**
  1. **`Khayal mutlaq` (absolute/cosmic imagination):** cosmos as God's self-disclosure (*tajalli*) in imaginal forms;
  2. **`Khayal munfasil` (detached imaginal world — non-attached to an individual's brain):** an objective imaginal order with its own subsistence — paradigmatically Gabriel taking a human (*bashar*) form (`19:17` cited as reference by thinkers in this tradition);
  3. **`Khayal muttasil` (attached personal imagination):** personal faculty's dreams, fantasies, combinations tied to one's own psyche/humors.
- **Corbin's `imaginal` vs `imaginary` (state carefully):** Henry Corbin coined *mundus imaginalis* / "imaginal" for the objective imaginal realm (`munfasil`) **against** reducing it to "merely imaginary" (fantasy/unreal subjective projection). Corbin resisted crude Jungian reduction of archetypal visions to mere private psychology — though Jung's language is sometimes loosely conflated with this by popular writers, keep the distinction crisp. And **never** reverse it: most everyday waking fantasy is `muttasil` (personal), so `F3`/`F4`/`LIM` discipline is mandatory before treating a private image as objective `munfasil` encounter.

### Mulla Sadra (Sadr al-Muta'allihin, d. 1640)
- **`Wujud dhihni` (mental existence):** Mental forms are **real modes of existence** — the soul brings forth substantial mental forms just as God originates external substantial forms, differing in **degree/intensity of being**, not a sheer nothingness. Rejects treating mental images as sheer non-existents like mere mirror glints detached from a subject's act.
- **Imagination is incorporeal ("psychic man" bridge):** An image larger than the brain cannot be literally *inside* a small lump of brain matter; the imaginative soul is an incorporeal-perceptual mode bridging **corporeal man** and **intellectual man** (`insan jismani` ↔ `insan nafsani` ↔ `insan 'aqli`).
- **Lower vs higher imaginal worlds:** Distinguish **lower internal imaginal world** (soul-generated fantasies, bodily desires and **satanic whispers/temptations**) from **higher detached imaginal world** (emanating from higher intellects/spiritual lights). Directly grounds why `F4` (fruit = tazkiya vs fujur/kibr) and `LIM` exist — vivid inner imagery is NOT proof of divine origin.
- **`Haraka jawhariyya` (substantial motion):** The soul itself undergoes substantial/intensifying motion through its actions and knowledge — philosophical lens behind `L10A` upward compounding spiral (labeled as Sadra's metaphysics, not physical lab motion).

## 6. Qur'anic-Linguistic Spine: Ibn Ashur (d. 1973) — alongside Ibn Kathir

Muhammad al-Tahir ibn Ashur's *al-Tahrir wa'l-Tanwir* provides the closest classical-modern linguistic-tafsir backbone (all tafsir positions below are **summaries of Ibn Ashur's tafsir on the cited ayat**, not verbatim page quotes unless retrieved via local corpus):

- **`2:31` (`al-asma' kullaha`):** Detailed proof of human khalifa merit — God taught Adam the names and Adam articulated them (`anbi' hum` — inform them of their names) → conceptual naming & articulation is the core of human cognitive khilafa. Supports `M4` (`Ism–Musamma` — name links to named reality) and `M5` (`Bayan`).
- **`2:30` (`khilafa`):** Defined as *tasarruf* (acting/disposing effectively in creatures in diverse ways) + *sann al-nizam* (establishing order/law/system) + teaching progeny succeeding generations — richer than "vicegerent" as a bare title; grounds `O4` (`E3` khilafa) and `L11` civilizational loop (teaching progeny = transmission to next generation).
- **`55:4` (`al-bayan`):** Ibn Ashur interprets `bayan` broadly as **`i'rab 'amma fi al-damir`** — expressing what is concealed in the mind/heart by speech, gesture, glance or any expressive sign — gifted to humans by *isti'dad* (innate God-given readiness) and divine inspiration of language. `isti'dad` = God-endowed preparedness to receive language/knowledge (`S0` readiness node).
  - **Contrast voice (`Ibn Kathir` on `55:4`):** Ibn Kathir cites al-Hasan al-Basri (*al-bayan yani al-nutq* — bayan means articulate speech), reading it in context of teaching Qur'an pronunciation. Present both side-by-side when explaining `Bayan` (`M5`); Mufakkira operationally includes speech, writing (`qalam` `96:4`) and expressive articulation while noting al-Hasan/Ibn Kathir's verbal-speech focus.
- **Two levels of `tadabbur`:** (1) details of revelation → discovering specific purposes/wisdoms (*maqasid* of particulars); (2) whole Qur'an / unified whole → source proof and overarching coherence (*naẓm* / mutual non-contradiction, `4:82`). This is the exact root of `R5` micro-maqasid + macro-nazm check (`L6`).
- **`2:260` (`sukun al-itminan`):** Ibrahim's request to *see* how God gives life to the dead is read by Ibn Ashur not as doubting God's power after knowing, but moving from discursive intellectual proof (`'ilm nazari burhani` through `ma'alaja al-fikr` — mental processing) to **settled/witnessed `sukun` of yaqin** (heart's tranquil witnessing of what reason already proved). Grounds `Y1`→`Y2` transition — and explains why `settle` caps `ZANN` at *working equanimity without Qat'i sukun*.
- **`42:51` & non-prophetic `ilham`:** Non-prophet inner inspiration (`ilham`) is **`ghayr muttarid wa-la munzabat`** — non-uniform/non-constant and unregulated, hence **non-`ma'sum`** (not protected from error) and never binding legislation. On `91:8` (*fa-alhamaha fujuraha wa-taqwaha*), Ibn Ashur explains *ilham* as God instilling impulse/knowledge without prior teaching/experience — and the verse itself pairs **fujur (transgression)** alongside **taqwa**! That single tafsir anchor explains why `I5_INNER` and `ilham` always carry `NON_MASUM` and must pass `F4` fruit check — a dream or inner impulse can pull toward *taqwa* OR *fujur*.
- **`35:8` (`tazyin` rejects advice):** Evil deed beautified until seen as good → person rejects counsel/naseeha because inside their own framing it looks good. Grounds **forced external Shura** in `F2`/`L7` and rejection of self-Shura in `exit-loop`.

## 7. Muhammad Iqbal (d. 1938) — Khudi, Deed & Progressive Creation

- **Three modes organically related:** Sense-perception of nature (empirical attitude toward nature as a sign), discursive thought, and intuition — Iqbal stresses **thought and intuition are organically related**, not enemies (mystic's intuition needs thought to communicate and test in history).
- **Finite Ego (`Khudi`) strengthened, not dissolved:** Ultimate Reality conceived as Ultimate Ego; finite ego's goal is self-affirmation and creative power under God, not annihilation into nothingness ("Nature is to the Divine Self as character is to the human self"). Feeds `L10A` (`Khudi` strengthening) vs self-erasure.
- **Initiative condition (`13:11`):** God co-operates with man "provided man takes the initiative" — divine aid meets human effort; passive fatalism is not khilafa. Grounds `O4` `initiative_13_11` and `SMALL_AMAL` loop exits.
- **Deed rather than idea & progressive creation:** "The Qur'an emphasizes deed rather than idea"; life as a "process of progressive creation" — ideas mature through action in time.
- **Mystic's stay vs Prophet's creative return:** Mystic wants to stay in inner beatitude; prophet returns into the sweep of time to create a new world of ideals in history — boundary that `O6` inner ecstasy is NOT the terminal goal of the pipeline (`O1`–`O4` world transformation is!). And **finality of prophethood (`33:40`)**: no new prophet/wahy after Muhammad; renewal is **ijtihad** — each generation **`"guided but unhampered"`** by blind copying of past forms. Backbone of `L11` Path C and `L11A` critique.

## 8. Cross-Cutting Tanzih & Boundary Rules (Never Drop These)

1. **Tanzih (`LIM`, `32:17`):** No image in `khayal` is God in His essence; "what no eye has seen..." exceeds all sensory/imaginal representation. Any output spatializing or portraying God as a creaturely image fails `F1`/`tanzih_violation`.
2. **Personal certainty ≠ legislation (`33:40`, `42:51`):** No `O6` or personal `mushahada` may become `O4` public binding religious law. Irreversible public action on non-Qat'i grounds must be bounded pilot (`pilot_only`).
3. **Imagination ≠ evidence of external fact:** A vivid, coherent, beautiful inner image (`TAKHYIL`) may be true art or moral symbol while being false as empirical claim. Check `kind` before `disposition`.