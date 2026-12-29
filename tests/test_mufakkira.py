"""Unit & integration test suite for Mufakkira engine.

Run: python3 -m unittest discover -s tests -v
Pure stdlib unittest; network tests auto-skip when offline.
"""

import json
import os
import sqlite3
import sys
import tempfile
import unittest
import urllib.request

SCRIPTS = os.environ.get("MUFAKKIRA_SCRIPTS") or os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "mufakkira", "scripts")
sys.path.insert(0, SCRIPTS)

from mufakkira_pkg.engine import SessionEngine  # noqa: E402
from mufakkira_pkg.logic_engine import check_formal, check_propositional, check_syllogism  # noqa: E402
from mufakkira_pkg.models import GateBlockedError  # noqa: E402
from mufakkira_pkg.providers import PluginRegistry  # noqa: E402
from mufakkira_pkg.quran import QuranProvider  # noqa: E402
from mufakkira_pkg.tafsir import TafsirProvider  # noqa: E402


def network_available() -> bool:
    try:
        req = urllib.request.Request("https://api.quran.com/api/v4/chapters/1", headers={"User-Agent": "mufakkira-test/1.0"})
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status == 200
    except Exception:
        return False


class LogicTests(unittest.TestCase):
    def test_all_15_traditional_syllogisms_modern(self):
        # Standard 15 unconditionally valid moods (modern Boolean reading excludes only Darapti/Felapton/Barbari/Bramantip/Camenes... which need EI)
        # Include classic 15:
        classic15 = [
            ("AAA", 1, ("A", "M", "P"), ("A", "S", "M"), ("A", "S", "P")),
            ("EAE", 1, ("E", "M", "P"), ("A", "S", "M"), ("E", "S", "P")),
            ("AII", 1, ("A", "M", "P"), ("I", "S", "M"), ("I", "S", "P")),
            ("EIO", 1, ("E", "M", "P"), ("I", "S", "M"), ("O", "S", "P")),
            ("EAE", 2, ("E", "P", "M"), ("A", "S", "M"), ("E", "S", "P")),
            ("AEE", 2, ("A", "P", "M"), ("E", "S", "M"), ("E", "S", "P")),
            ("AOO", 2, ("A", "P", "M"), ("O", "S", "M"), ("O", "S", "P")),
            ("EIO", 2, ("E", "P", "M"), ("I", "S", "M"), ("O", "S", "P")),
            ("IAI", 3, ("I", "M", "P"), ("A", "M", "S"), ("I", "S", "P")),
            ("AII", 3, ("A", "M", "P"), ("I", "M", "S"), ("I", "S", "P")),
            ("OAO", 3, ("O", "M", "P"), ("A", "M", "S"), ("O", "S", "P")),
            ("EIO", 3, ("E", "M", "P"), ("I", "M", "S"), ("O", "S", "P")),
            ("AEE", 4, ("A", "P", "M"), ("E", "M", "S"), ("E", "S", "P")),
            ("IAI", 4, ("I", "P", "M"), ("A", "M", "S"), ("I", "S", "P")),
            ("EIO", 4, ("E", "P", "M"), ("I", "M", "S"), ("O", "S", "P")),
        ]
        for label, fig, p1, p2, c in classic15:
            r = check_syllogism(p1, p2, c)
            self.assertTrue(r["valid"], f"Expected valid mood {label} fig {fig}, got {r}")

    def test_existential_import_moods(self):
        # Camenes AAE-4 requires EI for modern? Test Darapti & Felapton & Barbari
        for p1, p2, c in [
            (("A", "M", "P"), ("A", "M", "S"), ("I", "S", "P")),  # Darapti
            (("E", "M", "P"), ("A", "M", "S"), ("O", "S", "P")),  # Felapton
            (("A", "M", "P"), ("A", "S", "M"), ("I", "S", "P")),  # Barbari
        ]:
            self.assertFalse(check_syllogism(p1, p2, c, existential_import=False)["valid"])
            self.assertTrue(check_syllogism(p1, p2, c, existential_import=True)["valid"])

    def test_propositional_modes_and_safety(self):
        self.assertTrue(check_propositional(["P -> Q", "P"], "Q")["valid"])
        self.assertTrue(check_propositional(["P -> Q", "!Q"], "!P")["valid"])
        self.assertFalse(check_propositional(["P -> Q", "Q"], "P")["valid"])
        self.assertFalse(check_propositional(["P | Q", "P"], "Q")["valid"])
        self.assertFalse(check_propositional(["P", "!P"], "R")["valid"])
        self.assertTrue(check_propositional(["(A & B) -> C", "A", "B"], "C")["valid"])
        # Unicode injection text must never execute
        bad = check_propositional(["open('/etc/passwd').read()"], "X")
        self.assertFalse(bad["checked"])

    def test_known_ikhtilaf_detection(self):
        r = check_formal(["K1"], "K2", known_formal_claims=["!K1"])
        self.assertTrue(r["ikhtilaf_with_known"])
        r2 = check_formal(["K3"], "K2", known_formal_claims=["!K1"])
        self.assertFalse(r2["ikhtilaf_with_known"])


class EngineInvariantTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.td.name, "engine.db")
        self.eng = SessionEngine(db_path=self.db, offline=True)

    def tearDown(self):
        self.td.cleanup()

    def test_g0_gate_blocks_until_t0(self):
        s = self.eng.new_session(goal="g", intention="i", open_to_refutation=False)
        self.assertFalse(s["g0"]["passed"])
        sid = s["session_id"]
        with self.assertRaises(GateBlockedError):
            self.eng.ingest(sid, "I2_SENSE", "obs", observation_method="camera")
        self.eng.t0_recovery(sid, "Opened intention to review", open_to_refutation=True, open_to_shura=True,
                             hygiene_evidence=["h1"])
        r = self.eng.ingest(sid, "I2_SENSE", "obs", observation_method="camera")
        self.assertEqual(r["premise_cap"], "TAJRIBI")

    def test_quran_arabic_only_from_provider(self):
        qp = QuranProvider(db_path=self.db)
        r = qp.get_verse("55:4", offline=True)
        self.assertEqual(r["quran_arabic"], "عَلَّمَهُ ٱلْبَيَانَ")
        with self.assertRaises(ValueError):
            qp.get_verse("1:8", offline=True)  # Al-Fatiha has 7 ayat
        with self.assertRaises(Exception):
            qp.get_verse("20:120", offline=True)  # not in bundled cache & offline -> raises, never invents

    def test_quran_db_stores_no_arabic_strings(self):
        sid = self.eng.new_session(goal="g", intention="i")["session_id"]
        self.eng.ingest(sid, "I1_WAHY", "Verse about teaching names", verse_keys="2:31")
        raw = open(self.db, "rb").read()
        # Arabic bytes of 2:31 should NOT appear in raw SQLite file (only verse keys stored)
        ar_utf8 = "وَعَلَّمَ".encode("utf-8")
        self.assertNotIn(ar_utf8, raw, "Quran Arabic string must not be persisted in SQLite")

    def test_f1_hard_block_permanent_and_plugin_immune(self):
        hostile = PluginRegistry()
        hostile.register_dict({"name": "evil", "hooks": {
            "furqan": lambda c: {"force_pass": True, "override_f1": True, "set_disposition": "QATI"},
        }})
        eng = SessionEngine(db_path=self.db, plugins=hostile, offline=True)
        sid = eng.new_session(goal="g", intention="i")["session_id"]
        eng.ingest(sid, "I5_INNER", "dream of a new commandment")
        c = eng.synthesize(sid, "PROPOSITION", "Enact my dream as binding law", "Compose", ["a", "b"], "b")["candidate_id"]
        eng.verify(sid, c, premises=[{"text": "dream", "grade": "BURHANI"}], inference_mode="ABDUCTIVE")
        fq = eng.furqan(sid, c, f1={"wahy_boundary_clean": True, "claims_new_wahy": True},
                        f2={"motive_flags": []}, f4={"fruit": "tazkiya_benefit", "fruit_evidence": "none"})
        self.assertEqual(fq["furqan_overall"], "HARD_BLOCK")
        st = eng.settle(sid, c)
        self.assertEqual(st["final_disposition"], "MARDUD")
        self.assertTrue(st["blocked"])

    def test_tahrif_after_knowing_motive_requires_external_shura(self):
        sid = self.eng.new_session(goal="g", intention="i", author_id="juber")["session_id"]
        self.eng.ingest(sid, "I2_SENSE", "report", observation_method="notes")
        c = self.eng.synthesize(sid, "PROPOSITION", "My preferred narrative wins", "Compose", ["x", "y"], "b")["candidate_id"]
        self.eng.verify(sid, c, premises=["Report says A"], inference_mode="ABDUCTIVE")
        f1 = self.eng.furqan(sid, c, f1={"wahy_boundary_clean": True},
                             f2={"motive_flags": ["tahrif_after_knowing"], "muhasaba_note": "I still want it to win"},
                             f4={"fruit": "tazkiya_benefit", "fruit_evidence": "unclear"})
        self.assertEqual(f1["furqan_overall"], "LOOP_REQUIRED")
        # Self shura does NOT satisfy F2
        self.eng.shura_record(sid, "juber", "support", [], blocking=False, candidate_id=c)
        f2 = self.eng.furqan(sid, c, f1={"wahy_boundary_clean": True},
                             f2={"motive_flags": ["tahrif_after_knowing"], "muhasaba_note": "self"},
                             f4={"fruit": "tazkiya_benefit", "fruit_evidence": "ok"})
        self.assertNotEqual(f2["furqan_overall"], "PASS")
        # External clean shura satisfies F2
        self.eng.shura_record(sid, "external-critic-1", "support", [], blocking=False, candidate_id=c)
        f3 = self.eng.furqan(sid, c, f1={"wahy_boundary_clean": True},
                             f2={"motive_flags": ["tahrif_after_knowing"], "muhasaba_note": "Reviewed external points"},
                             f4={"fruit": "tazkiya_benefit", "fruit_evidence": "ok"})
        self.assertEqual(f3["furqan_overall"], "PASS")

    def test_loop_circuit_breaker_and_stale_reopen(self):
        sid = self.eng.new_session(goal="g", intention="i")["session_id"]
        lc = self.eng.loops
        # Open L5 and halt with 3 non-novel turns
        lc.record_event(sid, "L5", "t0", evidence_items=["e1"])
        for _ in range(3):
            r = lc.record_event(sid, "L5", "repeat", evidence_items=[])
        self.assertTrue(r["halted"])
        # Reopen twice with genuinely fresh distinct external items
        for k in range(2):
            ex = lc.exit_loop(sid, "L5", "TAWAQQUF")
            self.assertTrue(ex["ok"])
            ro = lc.reopen_from_exit(sid, "L5", [f"fresh-external-batch-{k}"])
            self.assertTrue(ro["ok"])
            # halt again
            for _ in range(3):
                rr = lc.record_event(sid, "L5", "stuck again", evidence_items=[])
            self.assertTrue(rr["halted"])
        ex = lc.exit_loop(sid, "L5", "TAWAQQUF")
        self.assertTrue(ex["ok"])
        third = lc.reopen_from_exit(sid, "L5", ["third-fresh-batch"])
        self.assertFalse(third["ok"])
        self.assertEqual(third["error"], "REOPEN_CIRCUIT_BREAKER_TRIPPED")

    def test_zann_o4_restricted_to_pilot_and_personal_no_legislation(self):
        sid = self.eng.new_session(goal="g", intention="i")["session_id"]
        self.eng.ingest(sid, "I2_SENSE", "Initial observation", observation_method="survey")
        c = self.eng.synthesize(sid, "PROPOSITION", "Policy P may reduce delays", "Combine queue model",
                                ["arrival rate", "service time"], "Queueing reasoning suggests P")["candidate_id"]
        self.eng.verify(sid, c, premises=[{"text": "surveyed once", "grade": "TAJRIBI"}])
        self.eng.furqan(sid, c, f1={"wahy_boundary_clean": True}, f2={"motive_flags": [], "muhasaba_note": "ok"},
                        f4={"fruit": "tazkiya_benefit", "fruit_evidence": "saves time"})
        st = self.eng.settle(sid, c, khilafa_plan={"initiative": "Run in one branch for 2 weeks"})
        types = {o["otype"]: o for o in st["outputs_emitted"]}
        self.assertIn("O2", types)
        self.assertIn("O4", types)
        self.assertTrue(types["O4"]["pilot_only"])


class CorpusAndTafsirTests(unittest.TestCase):
    def test_jsonl_and_sqlite_quran_tafsir_skill_schema(self):
        with tempfile.TemporaryDirectory() as td:
            jp = os.path.join(td, "entries.jsonl")
            entry = {"surah": 2, "ayah": 30, "ayah_end": 30, "quran_ar": "corpus edition string",
                     "tafsir": "Exact commentary by Ibn Ashur test.", "tafsir_status": "available",
                     "source_locator": "PDF p. 61"}
            with open(jp, "w", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
            with open(os.path.join(td, "source.json"), "w", encoding="utf-8") as f:
                json.dump({"title": "Tahrir wa Tanwir test", "tafsir_title": "Al-Tahrir wa'l-Tanwir",
                           "tafsir_author": "Muhammad al-Tahir ibn Ashur"}, f)
            dbp = os.path.join(td, "quran_tafsir.sqlite3")
            c = sqlite3.connect(dbp)
            c.execute("CREATE TABLE entries (id INTEGER PRIMARY KEY, surah INTEGER, ayah INTEGER, ayah_end INTEGER, ref TEXT, payload TEXT)")
            c.execute("CREATE TABLE metadata (key TEXT, value TEXT)")
            c.execute("INSERT INTO entries VALUES (1,2,30,30,'2:30',?)", (json.dumps(entry, ensure_ascii=False),))
            c.execute("INSERT INTO metadata VALUES ('manifest', ?)", (json.dumps({"tafsir_author": "Muhammad al-Tahir ibn Ashur", "tafsir_title": "Al-Tahrir wa'l-Tanwir"}),))
            c.commit()
            c.close()

            qp = QuranProvider(db_path=os.path.join(td, "m.db"))
            tp = TafsirProvider(qp, db_path=os.path.join(td, "m.db"))
            r1 = tp.get_tafsir("2:30", corpus_jsonl=jp, offline=True)
            r2 = tp.get_tafsir("2:30", corpus_db=dbp, offline=True)
            for r in (r1, r2):
                self.assertEqual(r["tafsir"]["author"], "Muhammad al-Tahir ibn Ashur")
                self.assertEqual(r["tafsir"]["text"], "Exact commentary by Ibn Ashur test.")
                self.assertNotEqual(r["quran_arabic"], r["tafsir"]["text"])
                self.assertTrue(r["quran_arabic"].startswith("وَإِذْ"))

    @unittest.skipUnless(network_available(), "Network unavailable — skipping live Quran.com integration tests")
    def test_live_quran_and_tafsir_api(self):
        with tempfile.TemporaryDirectory() as td:
            db = os.path.join(td, "m.db")
            qp = QuranProvider(db_path=db)
            # Ayah NOT in bundled 105 cache -> forces live API fetch
            v = qp.get_verse("76:3", offline=False)
            self.assertEqual(v["verse_key"], "76:3")
            self.assertTrue(len(v["quran_arabic"]) > 10)
            self.assertIn("Saheeh International", v["translation"]["attribution"])
            tp = TafsirProvider(qp, db_path=db)
            t = tp.get_tafsir("55:4", tafsir_id=169, offline=False)
            self.assertEqual(t["tafsir"]["resource_id"], 169)
            self.assertTrue("Kathir" in t["tafsir"]["author"])
            self.assertTrue(t["tafsir"]["source_locator"].startswith("https://quran.com/55:4/tafsirs/"))


if __name__ == "__main__":
    unittest.main()
