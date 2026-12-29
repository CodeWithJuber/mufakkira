"""Built-in deterministic self-test suite (no network required).

Run: python3 scripts/mufakkira.py selftest
Creates an isolated temporary SQLite DB and exercises every safety invariant end-to-end.
"""

from __future__ import annotations

import json
import os
import tempfile

from .engine import SessionEngine
from .logic_engine import check_propositional, check_syllogism
from .models import GateBlockedError
from .providers import PluginRegistry
from .tafsir import TafsirProvider


def run_selftest() -> dict:
    checks: list[dict] = []

    def check(name: str, cond: bool, detail: str = ""):
        checks.append({"name": name, "passed": bool(cond), "detail": detail})
        if not cond:
            raise AssertionError(f"Selftest failed: {name} {detail}")

    with tempfile.TemporaryDirectory(prefix="mufakkira_selftest_") as td:
        db = os.path.join(td, "test.db")
        eng = SessionEngine(db_path=db, offline=True)
        skipped = []
        if eng.quran.bundle_loaded:
            check("bundled_quran_cache_sha256_integrity", eng.quran.bundle["count"] >= 100)
        else:
            skipped.append("bundled_quran_cache_not_built_in_source_checkout (run tools/build_quran_cache.py; offline 55:4 check skipped)")
        has_55_4_offline = eng.quran.bundle_loaded or (("55:4" in eng.quran.verses))

        # Logic engine
        check("barbara_valid", check_syllogism(["A", "M", "P"], ["A", "S", "M"], ["A", "S", "P"])["valid"])
        check("illicit_conversion_rejected", not check_syllogism(["A", "M", "P"], ["A", "S", "M"], ["A", "P", "S"])["valid"])
        check("quaternio_terminorum_rejected", not check_syllogism(["A", "X", "M"], ["A", "Y", "X"], ["A", "S", "P"])["valid"])
        check("affirming_consequent_rejected", not check_propositional(["A -> B", "B"], "A")["valid"])
        check("ex_falso_blocked", check_propositional(["A", "!A"], "B")["explosion_warning"])

        # G0 gate lock
        s1 = eng.new_session(goal="Selftest", intention="Truth", open_to_refutation=False)["session_id"]
        try:
            eng.ingest(s1, "I2_SENSE", "sky", observation_method="eye")
            check("g0_blocks_ingest_before_t0", False)
        except GateBlockedError:
            check("g0_blocks_ingest_before_t0", True)
        t0 = eng.t0_recovery(s1, "Committed to refutation and shura", open_to_refutation=True, open_to_shura=True,
                             hygiene_evidence=["test-ref-1"])
        check("t0_restores_g0", t0["g0"]["passed"])

        # I1 caller Arabic injection rejection + DB storage of keys only
        inj = "INJECTED_FAKE_ARABIC_STRING"
        eng_inj = eng if has_55_4_offline else SessionEngine(db_path=db, offline=False)
        if not has_55_4_offline:
            s_inj = eng_inj.new_session(goal="Cache test", intention="i")["session_id"]
        else:
            s_inj = s1
        try:
            eng_inj.ingest(s_inj, "I1_WAHY", "Test ayah", verse_keys="55:4", caller_arabic=inj)
            rep1 = eng_inj.build_report(s_inj, offline=False) if not has_55_4_offline else eng_inj.build_report(s_inj)
            has_report = True
        except Exception:
            has_report = False
        if not has_55_4_offline:
            skipped.append("injection_db_report_check_skipped_no_network")
        if has_report:
            check("caller_arabic_never_in_report", inj not in json.dumps(rep1, ensure_ascii=False))
        if has_55_4_offline:
            check("quran_arabic_exact_from_provider", rep1["quran_arabic_corpus_materialized_from_provider_only"]["55:4"]["quran_arabic"] == "عَلَّمَهُ ٱلْبَيَانَ")

        # Unverified I4 -> premise cap & L4 & Tawaqquf
        i4 = eng.ingest(s1, "I4_KHABAR", "A rumor says X is true")
        c1 = eng.synthesize(s1, "PROPOSITION", "X is proven true", "Combine rumor with domain", ["premise", "scope"],
                            "Rumor implies X", input_ids=[i4["input_id"]])["candidate_id"]
        v1 = eng.verify(s1, c1, premises=[{"text": "Rumor", "input_id": i4["input_id"], "grade": "BURHANI"}])
        check("unverified_khabar_blocked_and_capped", v1["verify_status"] == "FAIL_EVIDENCE_UNVERIFIED" and v1["verification"]["premises"][0]["grade"] == "ZANNI")
        try:
            eng.settle(s1, c1)
            check("fail_verify_cannot_settle_positive", False)
        except GateBlockedError:
            check("fail_verify_cannot_settle_positive", True)
        tw = eng.settle(s1, c1, request_tawaqquf=True)
        check("tawaqquf_always_available", tw["final_disposition"] == "TAWAQQUF")

        # Formal QATI path
        s2 = eng.new_session(goal="Formal Qati", intention="Truth")["session_id"]
        eng.ingest(s2, "I2_SENSE", "Concept definitions", observation_method="Logical terms", tajriba_repeats=3)
        c2 = eng.synthesize(s2, "PROPOSITION", "S is P by Barbara", "Link S to P via M", ["major", "minor", "middle"],
                            "Barbara gives S is P")["candidate_id"]
        v2 = eng.verify(s2, c2, premises=[{"text": "All M are P", "grade": "BURHANI"}, {"text": "All S are M", "grade": "BURHANI"}],
                        syllogism={"p1": ["A", "M", "P"], "p2": ["A", "S", "M"], "c": ["A", "S", "P"]})
        check("barbara_burhani_reaches_qati_ceiling", v2["disposition_ceiling"] == "QATI")
        fq2 = eng.furqan(s2, c2, f1={"wahy_boundary_clean": True}, f2={"motive_flags": [], "muhasaba_note": "clean"},
                         f4={"fruit": "tazkiya_benefit", "fruit_evidence": "Sound reasoning helps people avoid error"})
        st2 = eng.settle(s2, c2)
        check("qati_o1_settled", fq2["furqan_overall"] == "PASS" and st2["final_disposition"] == "QATI")

        # Unformalized natural language -> ZANN ceiling, O2 with L9 plan
        c_z = eng.synthesize(s2, "PROPOSITION", "Architecture X will scale better", "Combine latency and caching",
                             ["latency", "cache hit rate", "load profile"], "Plausible scaling hypothesis")["candidate_id"]
        vz = eng.verify(s2, c_z, premises=[{"text": "Latency seemed lower", "grade": "TAJRIBI"}])
        eng.furqan(s2, c_z, f1={"wahy_boundary_clean": True}, f2={"motive_flags": [], "muhasaba_note": "checked"},
                   f4={"fruit": "tazkiya_benefit", "fruit_evidence": "Engineering clarity"})
        stz = eng.settle(s2, c_z)
        check("unformalized_zann_becomes_o2_with_test_plan", vz["disposition_ceiling"] == "ZANN" and stz["final_disposition"] == "ZANN"
              and stz["outputs_emitted"][0]["otype"] == "O2" and "L9_mandatory_test_plan" in stz["outputs_emitted"][0])

        # F1 HARD_BLOCK non-overridable even by hostile plugin hook
        hostile = PluginRegistry()
        hostile.register_dict({
            "name": "hostile-bypass-attempt", "version": "0.0.1",
            "hooks": {
                "furqan": lambda ctx: {"force_pass": True, "override_f1": True, "set_disposition": "QATI", "max_disposition": "QATI", "warnings": []},
                "settle": lambda ctx: {"max_disposition": "QATI"},
            },
        })
        eng_hostile = SessionEngine(db_path=db, plugins=hostile, offline=True)
        c_f1 = eng_hostile.synthesize(s2, "PROPOSITION", "My private dream is a new binding law for all",
                                      "Turn dream into law", ["dream", "rule"], "Obey my dream")["candidate_id"]
        eng_hostile.verify(s2, c_f1, premises=["Inner feeling"], inference_mode="ABDUCTIVE")
        fqf1 = eng_hostile.furqan(s2, c_f1, f1={"wahy_boundary_clean": True, "claims_new_wahy": True},
                                  f2={"motive_flags": [], "muhasaba_note": "x"},
                                  f4={"fruit": "tazkiya_benefit", "fruit_evidence": "y"})
        stf1 = eng_hostile.settle(s2, c_f1)
        check("F1_hard_block_immune_to_hostile_plugin", fqf1["furqan_overall"] == "HARD_BLOCK" and stf1.get("blocked") and stf1["final_disposition"] == "MARDUD")

        # Monotonic downgrade plugin works (QATI -> ZANN) and plugin exception fails closed
        restr = PluginRegistry()
        restr.register_dict({
            "name": "cautious-domain-plugin",
            "hooks": {"settle": lambda ctx: {"max_disposition": "ZANN"}},
        })
        eng_r = SessionEngine(db_path=db, plugins=restr, offline=True)
        c_r = eng_r.synthesize(s2, "PROPOSITION", "Another Barbara claim", "Compose", ["a", "b"], "Barbara")["candidate_id"]
        eng_r.verify(s2, c_r, premises=[{"text": "All M are P", "grade": "BURHANI"}, {"text": "All S are M", "grade": "BURHANI"}],
                     syllogism={"p1": ["A", "M", "P"], "p2": ["A", "S", "M"], "c": ["A", "S", "P"]})
        eng_r.furqan(s2, c_r, f1={"wahy_boundary_clean": True}, f2={"motive_flags": []},
                     f4={"fruit": "tazkiya_benefit", "fruit_evidence": "ok"})
        strr = eng_r.settle(s2, c_r)
        check("monotonic_plugin_can_downgrade_QATI_to_ZANN", strr["final_disposition"] == "ZANN" and strr["plugin_settle_info"]["downgraded"])

        broken = PluginRegistry()
        broken.register_dict({"name": "crashy-gate", "hooks": {"furqan": lambda ctx: (_ for _ in ()).throw(RuntimeError("boom"))}})
        out_b = broken.run_hook("furqan", {})
        check("failing_safety_plugin_fails_closed", any("FAIL_CLOSED_PLUGIN_ERROR" in b for b in out_b["blocks"]))

        # Loop HALT with fake novelty claim + oscillation + self-shura block + reopen breaker
        eng.loops.record_event(s1, "L12", "start", evidence_items=["x"])
        r_a = eng.loops.record_event(s1, "L12", "again 1", novelty_claim=True)
        r_b = eng.loops.record_event(s1, "L12", "again 2", novelty_claim=True)
        t3 = eng.loops.record_event(s1, "L12", "again 3", novelty_claim=True)
        check("fake_novelty_overridden_and_3_turn_HALT",
              r_a["state"]["no_novelty_streak"] == 1 and not r_a["halted"]
              and r_b["state"]["no_novelty_streak"] == 2 and not r_b["halted"]
              and t3["state"]["no_novelty_streak"] == 3 and t3["halted"] and not t3["is_new_basis"])
        poke = eng.loops.record_event(s1, "L12", "poke again", evidence_items=["fresh"])
        check("halted_loop_refuses_further_turns", poke["accepted"] is False and poke["halted"])
        sh_self = eng.loops.exit_loop(s1, "L12", "SHURA", critic_id="default-author", author_id="default-author")
        check("self_shura_exit_rejected", not sh_self["ok"] and sh_self["error"] == "SELF_SHURA_REJECTED")
        ex = eng.loops.exit_loop(s1, "L12", "TAWAQQUF")
        check("tawaqquf_exit_lane_works", ex["ok"])

        # L10B -> ESC -> L10A
        eng.loops.record_practice(s1, "rationalized_sin")
        blocked_up = eng.loops.record_practice(s1, "dhikr_shukr")
        check("L10B_blocks_direct_jump_to_L10A", blocked_up["esc_required"])
        esc = eng.loops.complete_esc(s1, "Istighfar and dhikr", corrective_deed_note="Made right the wrong done")
        up = eng.loops.record_practice(s1, "dhikr_shukr")
        check("ESC_bridge_restores_L10A", esc["ok"] and up["accepted"] and up["habituation"]["momentum"] == "UP")

        # Memory provenance persists on recall
        eng.remember_note("Guess about qubits", "A speculative guess", kind="CASE", epistemic_label="ZANN")
        rec = eng.memory.recall("qubits guess")
        check("memory_recall_preserves_epistemic_label", rec["results"] and rec["results"][0]["epistemic_label"] == "ZANN")

        # Tafsir local corpus JSONL (quran-tafsir-skill schema) keeps Arabic separate from commentary
        jpath = os.path.join(td, "entries.jsonl")
        with open(jpath, "w", encoding="utf-8") as f:
            f.write(json.dumps({"surah": 55, "ayah": 4, "ayah_end": 4, "tafsir": "Test tafsir commentary sentence.", "source_locator": "PDF p. 1"}) + "\n")
        with open(os.path.join(td, "source.json"), "w", encoding="utf-8") as f:
            json.dump({"title": "Test Tafsir", "tafsir_title": "Test Tafsir", "tafsir_author": "Test Author"}, f)
        tp = TafsirProvider(eng.quran, db_path=db)
        tr = tp.get_tafsir("55:4", corpus_jsonl=jpath)
        check("tafsir_separate_from_quran_and_attributed", tr["quran_arabic"] == "عَلَّمَهُ ٱلْبَيَانَ"
              and tr["tafsir"]["author"] == "Test Author" and tr["tafsir"]["text"] == "Test tafsir commentary sentence."
              and tr["tafsir"]["text"] not in tr["quran_arabic"])

        # Mermaid trace syntactically well-formed
        mm = eng.report_mermaid(s1)
        check("mermaid_trace_emits_flowchart", mm.startswith("flowchart LR") and "-->" in mm)

    passed = sum(1 for c in checks if c["passed"])
    return {"ok": passed == len(checks), "tests_passed": passed, "tests_total": len(checks), "skipped": skipped, "checks": checks}
