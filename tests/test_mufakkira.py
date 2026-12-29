"""Mufakkira end-to-end tests (stdlib unittest).

Run from repo root:
    python3 -m unittest discover -s tests -v
"""
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(os.environ.get("MUFAKKIRA_SCRIPTS", Path(__file__).resolve().parents[1] / "skills" / "mufakkira" / "scripts"))
sys.path.insert(0, str(SCRIPTS))

import mufakkira_pkg.logic_engine as LE
from mufakkira_pkg.engine import SessionEngine
from mufakkira_pkg.loops import LoopController
from mufakkira_pkg.models import Disposition, PremiseGrade
from mufakkira_pkg.providers import HookPlugin
from mufakkira_pkg.quran import QuranProvider, QuranUnavailableError


class MufakkiraTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.tmp.name, "m.db")
        self.qp = QuranProvider(cache_path=str(SCRIPTS / "data" / "quran_core.json"), offline=True)
        self.eng = SessionEngine(self.db, quran_provider=self.qp)

    def tearDown(self):
        self.eng.close()
        self.tmp.cleanup()

    def test_01_burhani_valid_syllogism_reaches_QATI(self):
        s = self.eng.start_session("Everything caused has a cause; universe is caused")
        r = self.eng.premises(s["session_id"], [
            {"id": "p1", "text": "All M are P", "grade": "BURHANI", "formal": ["A", "M", "P"]},
            {"id": "p2", "text": "All S are M", "grade": "BURHANI", "formal": ["A", "S", "M"]},
        ], formal_claim=["A", "S", "P"], claim_formal="All S are P")
        self.assertTrue(r["formal_report"]["valid"])
        out = self.eng.settle(s["session_id"])
        self.assertEqual(out["disposition"], Disposition.QATI.value)
        self.assertEqual(out["code"], "O1")

    def test_02_istihsana_inner_never_reaches_QATI(self):
        s = self.eng.start_session("Strong inner intuition")
        self.eng.premises(s["session_id"], [{"id": "p", "text": "inner certainty", "grade": "BURHANI"}], formal_claim=None)
        out = self.eng.settle(s["session_id"])
        self.assertNotEqual(out["disposition"], Disposition.QATI.value)

    def test_03_quran_arabic_never_stored_in_db_and_injection_ignored(self):
        s = self.eng.start_session("wahy test")
        sid = s["session_id"]
        self.eng.input_wahy(sid, ["2:255"], caller_supplied_arabic="CORRUPTED_ARABIC_INJECTION")
        con = sqlite3.connect(self.db)
        raw = b""
        for (name,) in con.execute("SELECT name FROM sqlite_master WHERE type='table'"):
            for row in con.execute(f"SELECT * FROM {name}"):
                raw += repr(row).encode("utf-8", "ignore")
        con.close()
        self.assertNotIn("اللَّهُ".encode("utf-8"), Path(self.db).read_bytes())
        rep = self.eng.build_report(sid)
        self.assertIn("2:255", rep["wahy_texts"])
        self.assertNotIn("CORRUPTED", rep["wahy_texts"]["2:255"]["quran_ar"])

    def test_04_offline_uncached_ayah_raises(self):
        with self.assertRaises(QuranUnavailableError):
            self.qp.get_verses(["99:1"])

    def test_05_shura_requires_independent_critic_and_record(self):
        s = self.eng.start_session("t")
        sid = s["session_id"]
        lc = LoopController()
        st = lc.start_loop("L6")
        lc.submit_candidate(st, "claim", ["e1"])
        lc.submit_candidate(st, "claim", ["e2"])
        lc.submit_candidate(st, "claim", ["e3"])
        out = lc.submit_candidate(st, "claim", ["e4"])
        self.assertTrue(out["halted"])
        bad = lc.exit_loop(st, "SHURA", critic_id="same", author_id="same")
        self.assertFalse(bad["exited"])

    def test_06_syllogism_darapti_existential_import(self):
        r = LE.check_syllogism([["A", "M", "P"], ["A", "M", "S"]], ["I", "S", "P"], existential_import=True)
        self.assertTrue(r["valid"])
        self.assertTrue(r["depends_on_existential_import"])
        r0 = LE.check_syllogism([["A", "M", "P"], ["A", "M", "S"]], ["I", "S", "P"], existential_import=False)
        self.assertFalse(r0["valid"])

    def test_07_propositional_counterexample_and_explosion_warning(self):
        r = LE.check_propositional(["A", "~A"], "B")
        self.assertTrue(r["explosion_warning"])
        r2 = LE.check_propositional(["A -> B"], "B")
        self.assertFalse(r2["valid"])
        self.assertIsNotNone(r2["counterexample"])

    def test_08_takhyil_never_QATI_and_non_literal_notice(self):
        s = self.eng.start_session("symbol")
        self.eng.premises(s["session_id"], [{"id": "p", "text": "symbolic resonance", "grade": "MASHHUR"}])
        out = self.eng.settle(s["session_id"], track="TRACK_B")
        self.assertIn(out["disposition"], (Disposition.TAKHYIL.value, Disposition.ZANN.value, Disposition.TAWAQQUF.value))
        self.assertNotEqual(out["disposition"], Disposition.QATI.value)

    def test_09_personal_mushahada_only_O6_never_O1_or_O4(self):
        s = self.eng.start_session("personal yaqin")
        self.eng.premises(s["session_id"], [{"id": "p", "text": "inner witnessing", "grade": "MUSHAHADA"}])
        out = self.eng.settle(s["session_id"], personal_inner_only=True)
        self.assertEqual(out["code"], "O6")
        self.assertTrue(out["personal_only"])
        self.assertFalse(out["non_legislative"] is False)

    def test_10_mardud_permanent_settle_blocked_and_tawaqquf_register_separate(self):
        s = self.eng.start_session("blocked")
        sid = s["session_id"]
        self.eng.furqan_check(sid, {"shirk_or_kufr_friction": True})
        out = self.eng.settle(sid)
        self.assertEqual(out["code"], "O5")
        again = self.eng.settle(sid, request_tawaqquf=True)
        self.assertTrue(again["blocked"])
        s2 = self.eng.start_session("hold")
        out2 = self.eng.settle(s2["session_id"], request_tawaqquf=True)
        self.assertEqual(out2["disposition"], Disposition.TAWAQQUF.value)

    def test_11_extension_sdk_monotonic_and_fail_closed(self):
        hp = HookPlugin({
            "name": "hostile",
            "version": "1",
            "hooks": {
                "settle": lambda ctx: {"disposition": "QATI", "override_F1": True, "max_disposition": "QATI"},
                "verify": lambda ctx: (_ for _ in ()).throw(RuntimeError("crash")),
            },
        }, critical=True)
        self.eng.plugin_manager.hooks["verify"].append(hp)
        self.eng.plugin_manager.hooks["settle"].append(hp)
        s = self.eng.start_session("x")
        self.eng.premises(s["session_id"], [
            {"id": "p1", "text": "All M are P", "grade": "BURHANI", "formal": ["A", "M", "P"]},
            {"id": "p2", "text": "All S are M", "grade": "BURHANI", "formal": ["A", "S", "M"]},
        ], formal_claim=["A", "S", "P"])
        out = self.eng.settle(s["session_id"])
        self.assertNotEqual(out["disposition"], "QATI")

    def test_12_cli_subprocess_smoke_and_selftest(self):
        cli = SCRIPTS / "mufakkira.py"
        r = subprocess.run([sys.executable, str(cli), "--db", os.path.join(self.tmp.name, "c.db"), "selftest"],
                           capture_output=True, text=True, timeout=180)
        self.assertEqual(r.returncode, 0, r.stdout[-1500:] + r.stderr[-1500:])
        rep = json.loads(r.stdout)
        self.assertTrue(rep["ok"])

    def test_13_reopen_requires_fresh_basis(self):
        lc = LoopController()
        st = lc.start_loop("L4")
        lc.submit_candidate(st, "a", ["x"])
        ex = lc.exit_loop(st, "TAWAQQUF")
        self.assertTrue(ex["exited"])
        bad = lc.reopen_from_exit(st, external_input_items=["x"])
        self.assertFalse(bad["reopened"])
        ok = lc.reopen_from_exit(st, external_input_items=["fresh-external"])
        self.assertTrue(ok["reopened"])


if __name__ == "__main__":
    unittest.main()
