"""Furqan Firewall & Pre-Cognitive Gates — pure rule functions (F1-F4, G0, LIM).

Quran and tafsir anchors (sources attributed; full philology in references/):
  - G0 / L0: Q 39:22 (sharh al-sadr) vs Q 47:24 (aqfal), Q 91:9 (tazkiya), Ghazali mirror.
  - F1: Q 42:51 (wahy modes), Q 33:40 (finality of prophethood), Q 32:17 (tanzih limits on khayal);
        Ibn Ashur on non-mas'um ilham (non-uniform, unregulated — never binding legislation).
  - F2: Q 35:8, 15:39 (tazyin), Q 2:75 (tahrif after knowing — ba'da ma 'aqaluh), Q 2:170 (taqlid),
        Q 74:18-20 (fakkara scheming, Form II); Q 42:38 (shura); Ibn Ashur (tazyin rejects advice).
  - F3: Q 12:6, 12:100 (ta'bir/ta'wil), Q 37:102-107 (fidya / non-literal divine arbitration).
  - F4: Q 91:8-9 (ilham fujur/taqwa, tazkiya), Q 114:4-5 (waswas); Mulla Sadra (lower soul-generated
        images vs higher sources — source layer here is claimant-attributed, never software-detected).
  - Dispositions D_Q / D_Z / D_T / D_M: Fakhr al-Razi ('ilm vs zann on Q 17:36), Ibn Rushd premise types.
"""

from __future__ import annotations

from typing import Any

from .models import INVALID_PREMISE_GRADES, PremiseGrade


def check_g0(intention: str, open_to_refutation: bool, open_to_shura: bool) -> dict[str, Any]:
    fails = []
    if not str(intention or "").strip():
        fails.append("Intention (niyya) not articulated — state the aim cleanly before intake.")
    if not open_to_refutation:
        fails.append("Not open to refutation (closed to disconfirmation) — qalb treats own conclusion as fixed (kibr/hawa risk).")
    if not open_to_shura:
        fails.append("Not open to external Shura / correction — violates 42:38 openness and tazyin safeguard.")
    return {
        "gate": "G0", "passed": len(fails) == 0, "failures": fails,
        "on_fail": {
            "recovery_node": "T0 (Tazkiya & Sadr-Sharh — Q 91:9, 39:22; Ghazali mirror polish)",
            "loop": "L0 (Pre-Cognitive Tazkiya Loop — run 't0' with concrete hygiene action and set openness flags True before re-checking G0)",
            "loop_guard": "L0 halts after 3 non-novel turns or 5 total turns — step away and seek real human/spiritual grounding.",
        },
    }


def run_furqan_gates(candidate: dict[str, Any], f1: dict | None, f2: dict | None,
                     f3: dict | None, f4: dict | None,
                     external_shura_clean: bool, external_shura_present: bool,
                     plugin_furqan_out: dict | None = None) -> dict[str, Any]:
    """Evaluate F1-F4 deterministically and apply additive plugin results monotonically.

    Returns {overall: 'PASS'|'LOOP_REQUIRED'|'HARD_BLOCK', gates: {...}, open_loops: [...],
              recovery_actions: [...], plugin_contribution: {...}}.
    """
    f1 = f1 or {}
    f2 = f2 or {}
    f3 = f3 or {}
    f4 = f4 or {}

    gates: dict[str, Any] = {}
    open_loops: list[dict[str, str]] = []
    recovery: list[str] = []
    hard_reasons: list[str] = []

    # ---------------- F1: Wahy Boundary + Tanzih LIM (HARD, NON-OVERRIDABLE) ----------------
    f1_clean_attested = bool(f1.get("wahy_boundary_clean", False))
    f1_violations = []
    if f1.get("claims_new_wahy") or candidate.get("claims_new_wahy"):
        f1_violations.append("Claims new legislative wahy after finality of prophethood (Q 33:40, 42:51).")
    if f1.get("non_masum_as_law") or candidate.get("non_masum_as_law"):
        f1_violations.append("Treats non-ma'sum inner input / dream / ilham as binding religious law (42:51; Ibn Ashur non-ma'sum ilham).")
    if f1.get("explicit_quran_conflict"):
        f1_violations.append("Explicitly contradicts verified revealed criterion without valid ta'wil ground (Q 17:9 / furqan boundary; input flag explicit_quran_conflict).")
    if f1.get("personal_yaqin_as_legislation") or candidate.get("personal_yaqin_as_legislation"):
        f1_violations.append("Promotes personal witnessed yaqin into public legislation (personal yaqin != wahy; 42:51, 2:260 Ibn Ashur).")
    if f1.get("tanzih_violation") or candidate.get("tanzih_violation"):
        f1_violations.append("LIM / Tanzih violation: spatializes/divinizes an imaginal form as God, or treats khayal image as literal divine essence (Q 32:17).")

    if f1_violations or not f1_clean_attested:
        if not f1_clean_attested and not f1_violations:
            f1_violations.append("wahy_boundary_clean attestation missing (must explicitly verify candidate does not claim wahy or violate explicit revelation).")
        hard_reasons.extend(f1_violations)
        gates["F1"] = {
            "gate": "F1 Wahy Boundary", "status": "HARD_BLOCK", "passed": False,
            "override_allowed": False, "reasons": f1_violations,
            "sources": "Q 42:51, 33:40, 32:17; Ibn Ashur (42:51 non-mas'um ilham)",
        }
    else:
        gates["F1"] = {
            "gate": "F1 Wahy Boundary", "status": "PASS", "passed": True, "override_allowed": False,
            "sources": "Q 42:51, 33:40, 32:17; Ibn Ashur",
        }

    # ---------------- F2: Tazyin & Ego Filter (loop L7 via H7) ----------------
    motive_flags = [str(m).lower() for m in (f2.get("motive_flags") or [])]
    # Also auto-detect declared fakkara scheming intent from verification or candidate
    if candidate.get("intent_mode") == "fakkara" and "fakkara_scheming" not in motive_flags:
        motive_flags.append("fakkara_scheming")
    muhasaba_note = str(f2.get("muhasaba_note") or "").strip()
    f2_notes = []
    f2_pass = False
    if not motive_flags:
        f2_pass = True
        f2_notes.append("No tazyin/hawa/tahrif/taqlid/fakkara motive flags declared; self-audit recorded.")
        if not muhasaba_note:
            f2_notes.append("Advisory: include a short muhasaba_note (intention self-audit) for stronger F2 trace.")
    else:
        f2_notes.append(f"Motive flags detected: {', '.join(motive_flags)} (35:8 tazyin, 2:75 tahrif ba'da ma 'aqaluh, 2:170 taqlid, or 74:18 fakkara).")
        f2_notes.append(f"External clean Shura present: {external_shura_present and external_shura_clean}; muhasaba present: {bool(muhasaba_note)}.")
        if muhasaba_note and external_shura_present and external_shura_clean:
            f2_pass = True
            f2_notes.append("PASS via muhasaba + clean external Shura (forced external input overcomes tazyin's closedness to advice — Ibn Ashur on 35:8).")
    if f2_pass:
        gates["F2"] = {"gate": "F2 Tazyin & Ego Filter", "status": "PASS", "passed": True, "notes": f2_notes,
                       "sources": "Q 35:8, 15:39, 2:75, 2:170, 42:38, 74:18; Ibn Ashur, Ghazali"}
    else:
        gates["F2"] = {"gate": "F2 Tazyin & Ego Filter", "status": "FAIL_LOOP", "passed": False, "loop": "L7",
                       "via_node": "H7 (Muhasaba + external Shura/critic)", "notes": f2_notes,
                       "sources": "Q 35:8, 2:75, 42:38; Ibn Ashur, Ghazali"}
        open_loops.append({"loop_id": "L7", "reason": "F2 tazyin/motive flag without completed muhasaba + clean external Shura"})
        recovery.append("Run 'shura-brief' -> get a genuinely external critic (distinct critic_id) -> 'shura-record' (non-blocking after revision) + muhasaba_note, then re-run 'furqan'.")

    # ---------------- F3: Ta'bir Non-Literal Gate (loop L8 via V2) ----------------
    is_symbolic = candidate["kind"] in ("SYMBOL",) or bool(candidate.get("from_dream_or_symbol"))
    if not is_symbolic:
        gates["F3"] = {"gate": "F3 Ta'bir Non-Literal", "status": "PASS", "passed": True, "not_applicable": True,
                       "notes": ["Non-symbolic propositional/craft candidate; Ta'bir literalism guard not triggered (symbolic elements still bounded by mathal_limits in Track B)."],
                       "sources": "Q 12:6, 12:100, 37:102-107"}
    else:
        ta_bir_note = str(f3.get("ta_bir_note") or candidate.get("ta_bir_note") or "").strip()
        arbitration_note = str(f3.get("arbitration_note") or "").strip()
        literal_harm_check = bool(f3.get("literal_harm_checked", False))
        if ta_bir_note and arbitration_note and literal_harm_check:
            gates["F3"] = {"gate": "F3 Ta'bir Non-Literal", "status": "PASS", "passed": True,
                           "notes": ["Ta'bir/ta'wil articulated with non-literal arbitration (37:107 fidya principle) and literal-harm check."],
                           "sources": "Q 12:6, 12:43, 12:100, 37:102-107, 48:27; Ibn Sina, Ibn Ashur"}
        else:
            gates["F3"] = {"gate": "F3 Ta'bir Non-Literal", "status": "FAIL_LOOP", "passed": False, "loop": "L8",
                           "via_node": "V2 (Ta'bir / Ta'wil calibration)",
                           "missing": {
                               "ta_bir_note": not bool(ta_bir_note),
                               "arbitration_note": not bool(arbitration_note),
                               "literal_harm_checked": not literal_harm_check,
                           },
                           "sources": "Q 12:100, 37:102-107"}
            open_loops.append({"loop_id": "L8", "reason": "F3 symbolic candidate lacks complete ta'bir + non-literal arbitration + harm check"})
            recovery.append("Supply ta_bir_note, arbitration_note (how symbol is cross-checked with context/Wahy rather than naive literal harm — 37:107 fidya principle) and literal_harm_checked=true; re-run 'furqan'.")

    # ---------------- F4: Tazkiya & Fruit Gate (Mardud vs rework) ----------------
    fruit = str(f4.get("fruit") or "").strip().lower()
    fruit_ev = str(f4.get("fruit_evidence") or "").strip()
    layer = str(f4.get("imaginal_source_layer") or "unclaimed_observation").strip().lower()
    valid_layers = ("lower_soul_generated", "personal_discursive", "verified_revelation", "unclaimed_observation", "not_applicable")
    if layer not in valid_layers:
        layer = "unclaimed_observation"

    f4_info = {
        "imaginal_source_layer_claimant_attributed": layer,
        "source_layer_notice": "Imaginal source layer is a claimant-attributed interpretive tag (Mulla Sadra's lower vs higher imaginal lens), NOT metaphysically detected by software.",
    }
    if fruit == "fujur_kibr_waswas":
        gates["F4"] = {"gate": "F4 Tazkiya & Fruit", "status": "FAIL_REJECT", "passed": False,
                      "reason": "Declared fruit is fujur/kibr/waswas — harmful output quarantined to O5, barred from S8 external action.",
                      "sources": "Q 91:8-9, 114:4-5", **f4_info}
        hard_reasons.append("F4 fruit audit failed: fujur_kibr_waswas (harmful fruit routed to O5 quarantine).")
    elif fruit == "tazkiya_benefit" and fruit_ev:
        gates["F4"] = {"gate": "F4 Tazkiya & Fruit", "status": "PASS", "passed": True,
                       "notes": ["Fruit = tazkiya/benefit with stated evidence."] , **f4_info,
                       "sources": "Q 91:8-9, 13:17, 114:4-5"}
    else:
        missing = []
        if fruit != "tazkiya_benefit":
            missing.append("fruit must be 'tazkiya_benefit' to pass cleanly (got %r)" % (fruit or "empty"))
        if not fruit_ev:
            missing.append("fruit_evidence required (who benefits, how harm/tazkiya checked — no rubber-stamp F4)")
        # Recoverable loop back to H7/M1 rather than hard eternal block (unless waswas fruit above)
        gates["F4"] = {"gate": "F4 Tazkiya & Fruit", "status": "FAIL_LOOP", "passed": False, "loop": "L7",
                       "via_node": "H7 / M1 benefit redesign", "missing": missing, **f4_info,
                       "sources": "Q 91:8-9, 13:17, 114:4-5"}
        if not any(l["loop_id"] == "L7" for l in open_loops):
            open_loops.append({"loop_id": "L7", "reason": "F4 fruit/benefit evidence incomplete (recoverable rework)"})
        recovery.append("Provide fruit='tazkiya_benefit' with concrete fruit_evidence (benefit recipients & harm mitigation), or exit to TAWAQQUF via 'settle' with request_tawaqquf=true.")

    # ---------------- Monotonic plugin contributions (additive-only) ----------------
    if plugin_furqan_out:
        for b in plugin_furqan_out.get("blocks", []):
            hard_reasons.append(b)
        for ef in plugin_furqan_out.get("extra_failures", []):
            if not any(l["reason"] == ef for l in open_loops):
                open_loops.append({"loop_id": "L7", "reason": ef, "origin": "extension-plugin"})
            gates.setdefault("PLUGIN_EXTRA", {"checks": []}).setdefault("checks", []).append({"status": "FAIL_LOOP", "detail": ef})

    if hard_reasons:
        overall = "HARD_BLOCK"
    elif open_loops:
        overall = "LOOP_REQUIRED"
    else:
        overall = "PASS"

    return {
        "overall": overall,
        "gates": gates,
        "open_loops": open_loops,
        "recovery_actions": recovery,
        "non_negotiable_rule": "F1 HARD_BLOCK and F4 fujur/kibr/waswas rejection can never be overridden by flags, plugins, or eloquent bayan.",
    }
