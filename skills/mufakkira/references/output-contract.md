# Output Contract — How to Present Mufakkira Results to the User

When Mufakkira ran on a non-trivial question, structure the final answer in clearly separated sections matching this contract. Match the user's language/register for explanations (Hinglish/English/Urdu-Arabic terms as user uses), while keeping **Quran Arabic verbatim** and **English/Urdu translations attributed**.

## 1. Epistemic Status Banner (At the Top — Never Bury Disposition)

For each settled item or the main answer, state its disposition badge right at the top:

- **`QATI / O1` — Verified Knowledge (Burhani proof or verbatim Wahy-criterion citation):** Quote the engine's `Y1_confidence_label` and `proof_type`. State scope limits (e.g., syllogism terms' definitions, premises assumed `BURHANI`).
- **`ZANN / O2` — Working Hypothesis (open to test, NOT settled fact):** State why ceiling is `ZANN` (e.g., `TAJRIBI` premises, inductive/abductive mode, unformalized natural-language premises, or plugin downgrade). Attach the **`L9` test plan** (`smallest_safe_test`, `disconfirming_evidence`, `success_criteria`) — fill concrete values in `settle`'s `test_plan` before presenting so it isn't template text.
- **`TAKHYIL / O3` — Creative / Symbolic Form (parable, art, `San'a`, metaphor):** State what it evokes and **where the analogy stops** (`mathal_limits` / `13:17` foam boundary). Explicit non-literal notice when symbol could be mistaken for physics or law.
- **`W1 / TAWAQQUF` — Judgment Suspended (`D_M` hold branch):** Say plainly *"Evidence is not sufficient to assert this yet (`17:36`, `49:6`); judgment is held in Tawaqquf while L4 remains open"*, listing exactly what evidence would settle it. Distinguish from `O5` (rejected).
- **`MARDUD / O5` — Rejected / Quarantined (`D_M` reject branch):** State which gate hard-blocked it (`F1` Wahy boundary, `F4` fujur/kibr/waswas, or plugin safety block). Do not present quarantined content as usable advice; explain why it was rejected and what legitimate boundary-respecting alternative exists.
- **`O6` — Inner / Personal Witness (`mushahada`, `dhawq`):** Label `personal_only`, `not_proof_for_others`, `non_legislative`. Never present personal `O6` as public proof or binding religious command.

If several candidates ran, use a compact summary table first:

| Item | Disposition | Why (proof type / premise ceiling / failed gate) | Next action |
|---|---|---|---|

Also show one-line `Y2` (`Y2_sukun_status`) interpretation when discussing inner certainty (`2:260` Ibn Ashur transition vs provisional working peace).

## 2. Qur'an Arabic — Verbatim, Standalone, Sourced

For every ayah quoted:
- Copy **character-for-character** from `quran_arabic` in `quran` or `report` JSON (`quran_arabic_corpus_materialized_from_provider_only`). Do not normalize diacritics, convert `ٱ` to `ا`, or strip `ۖ`/`ۚ` waqf marks by hand — copy the exact string.
- Write reference as `Surah Name (s:a)` and locator URL (`https://quran.com/s:a`).
- Never append translation in the same line without labels. Use sub-blocks:

> **Qur'an — [Surah Name] (`s:a`)** *(Uthmani text, Quran.com)*  
> [exact `quran_arabic`]
>
> **English translation — Saheeh International (Quran.com resource 20):**  
> [exact `translation.text`]

If offline and an ayah is not cached, **cite `Q s:a` by reference only** and state that Arabic was not fetched offline — never type Arabic from memory.

## 3. Tafsir Layer — Named Voices, Attributed, Paraphrase Marked

Separate heading: **Tafsir / Scholarly Commentary** (never merged into Qur'an block).

For each tafsir used from `tafsir` command:
- Use `attribution` (`author — work`) and `source_locator` (exact PDF page or `https://quran.com/.../tafsirs/...`).
- If quoting `tafsir.text` directly, put it in quotation marks/blockquote verbatim (HTML already stripped by script — wording unchanged).
- If summarizing in your own words, prefix *"Summarizing [author]'s reading on `s:a`..."* — never put quotation marks around a summary.
- Show disagreement where present (e.g., Ibn Ashur's broad `bayan` = expressing inner maqasid vs Ibn Kathir citing al-Hasan al-Basri `bayan` = articulate speech).
- For Ibn Ashur positions not retrieved verbatim from local corpus in this session: clearly label as **paraphrased summary of Ibn Ashur's position on `s:a`** from reference notes, NOT a verbatim page quote.
- If source returned `missing-in-source` or `missing-in-corpus`, say so explicitly rather than filling the gap.

## 4. Philosophical Lenses & Creative Synthesis (Clearly Labeled as Analysis / Imagination)

Separate heading: **Philosophical Lenses & Creative Synthesis (Analysis, Not Revelation Text)**.

- Attribute views by name ("Ibn Sina's `mutakhayyila` combines retained images... whereas Suhrawardi rejects ventricle-box localization..."), preserving disagreements and the two `al-Razi` identities (Abu Bakr's heterodox boundary flagged).
- Mark creative outputs (`ta_lif` novel composition, `mathal` analogy map) as **creative synthesis** (`Ta'lif`/`Mathal`), alongside their `mathal_limits`.
- Mark Mufakkira's own rules (stage IDs, `L0–L12` numbering, 3-turn `HALT` fingerprint rule, disposition ceilings) as **engineered workflow synthesis** inspired by those sources — not a diagram found in the Qur'an or in Ibn Sina's manuscripts.

## 5. Loops, Critics & Real-World Next Steps

Include a short trace summary:
- Which loops opened and why (`L0`, `L1` recall, `L2` compose-decompose, `L4` evidence, `L5` mantiq, `L6` ikhtilaf, `L7` tazyin/muhasaba, `L8` ta'bir, `L12` shubha).
- If `HALT_ENFORCED` fired: say clearly why iteration stopped and which of the 4 exit lanes was taken (`TAWAQQUF`, `SMALL_AMAL`, `DHIKR_TAZKIYA`, external `SHURA`).
- If `Shura` was used: state who/what external context supplied `critic_id`, its `verdict` and main `objections` honestly (including criticisms you had to revise for!). If critic rejected or blocked, do not hide it.
- If `L10A/L10B` habituation was used: include the self-audit disclaimer verbatim or in substance (behavioral habit-direction proxy, not soul measurement).
- Optional Mermaid trace block: get from `python3 "$MUFAKKIRA_CLI" report --session S-XXXX --format mermaid` and wrap in ` ```mermaid ... ``` ` (this output uses canonical `flowchart LR` and `-->` edges validated with `mermaid-cli`).

## 6. Domain Safety Deferrals

- **Fatwa / contested legal rulings:** Provide sourced context and defer to a qualified scholar or mufti; do not issue a binding ruling merely because a candidate passed `F1`–`F4`.
- **Medical, legal, financial high-stakes:** Label `ZANN`/pilot bounds and defer to a licensed professional. Encourage using `--plugin-file` domain guard plugins (see `extension-sdk.md`).
- **Hadith citations:** Only cite hadith texts/numbers if retrieved from a verified corpus in front of you; do not state authenticity grades from memory.