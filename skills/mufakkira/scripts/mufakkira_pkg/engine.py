"""SessionEngine — S0-S8 state machine, provenance-capped epistemic ceiling, outputs & audit.

Non-negotiable invariants enforced in code (not left to prompt goodwill):
  1. G0 must pass before ingest/synthesize/verify. T0 recovery opens L0; cannot skip S0.
  2. Quran Arabic is NEVER stored from caller text. Sessions store only `verse_key` references;
     Arabic is materialized exclusively from QuranProvider (cache SHA-256 or live API).
  3. Premise grades are CAPPED by provenance (I5 inner -> never BURHANI; unverified I4 -> blocks
     as unverified khabar -> W1 Tawaqquf; wahm estimate -> zanni; mushahada -> personal scope only).
  4. Formal validity (R4) != material certainty of premises (Fakhr al-Razi 'ilm vs zann, Q 17:36):
       - QATI public O1 requires WAHY_VERIFIED/BURHANI premises + machine-verified formal proof
         (or direct_text_only verbatim Wahy restatement).
       - Unformalized reasoning or ZANNI/TAJRIBI/MAQBUL premises settle at best as ZANN -> O2 with
         a mandatory L9 empirical test plan (never taught as settled dogma).
       - Symbolic/craft Track B settles as TAKHYIL -> O3 ('mathal'/'ibra', non-literal notice).
  5. F1 Wahy-boundary hard block and F4 fujur/kibr/waswas rejection create O5 quarantine records
     and can NEVER be externalized, overridden by flags or weakened by extension plugins.
  6. TAWAQQUF (withholding judgment) and MARDUD (rejecting) are ALWAYS available safe exits —
     neither asserts a positive claim, so neither requires passing assertion gates.
  7. L7/F2 external Shura requires a recorded critique receipt from critic_id != author_id
     with blocking=False. Self-critique (self-muhasaba) is recorded honestly but does not
     satisfy external Shura (35:8 tazyin risk).
"""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from typing import Any

from .firewall import check_g0, run_furqan_gates
from .logic_engine import check_formal
from .loops import HABIT_DISCLAIMER, LoopController
from .memory import KhayalHafizaStore
from .models import (
    CandKind, DataIntegrityError, Disposition, GateBlockedError, InputKind,
    INVALID_PREMISE_GRADES, MufakkiraError, PremiseGrade, SHURA_VERDICTS, ZANNI_CAPPED_GRADES,
    parse_enum,
)
from .providers import PluginRegistry
from .quran import QuranProvider, parse_verse_key
from .tafsir import TafsirProvider

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

GRADE_ORDER = {
    "QATI": 3, "ZANN": 2, "TAKHYIL": 2, "TAWAQQUF": 1, "MARDUD": 0,
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class SessionEngine:
    def __init__(self, db_path: str | None = None, plugins: PluginRegistry | None = None,
                 offline: bool = False) -> None:
        if not db_path:
            db_path = os.environ.get(
                "MUFAKKIRA_DB",
                os.path.join(os.getcwd(), ".mufakkira", "mufakkira.db"),
            )
        # Never write inside a read-only skill mount: fallback to /tmp if cwd unwritable
        try:
            os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
            test_conn = sqlite3.connect(db_path, timeout=5)
            test_conn.execute("SELECT 1")
            test_conn.close()
        except Exception:
            db_path = os.path.join("/tmp", "mufakkira", "mufakkira.db")
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.db_path = os.path.abspath(db_path)
        self.offline = offline
        self.plugins = plugins or PluginRegistry()
        self.quran = QuranProvider(db_path=self.db_path)
        self.tafsir = TafsirProvider(self.quran, db_path=self.db_path)
        self.memory = KhayalHafizaStore(self.db_path)
        self.loops = LoopController(self.db_path)
        self._init_db()

    # ------------------------------------------------------------------
    # Storage helpers
    # ------------------------------------------------------------------
    def _conn(self) -> sqlite3.Connection:
        c = sqlite3.connect(self.db_path, timeout=30)
        c.row_factory = sqlite3.Row
        return c

    def _init_db(self) -> None:
        with self._conn() as c:
            c.executescript(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    author_id TEXT NOT NULL,
                    goal TEXT NOT NULL,
                    intention TEXT NOT NULL,
                    open_to_refutation INTEGER NOT NULL,
                    open_to_shura INTEGER NOT NULL,
                    g0_passed INTEGER NOT NULL,
                    stage TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS inputs (
                    input_id TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    verse_keys TEXT NOT NULL DEFAULT '[]',
                    tags TEXT NOT NULL DEFAULT '[]',
                    verified INTEGER NOT NULL DEFAULT 0,
                    premise_cap TEXT NOT NULL DEFAULT 'ZANNI',
                    meta_json TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL,
                    PRIMARY KEY (session_id, input_id)
                );
                CREATE TABLE IF NOT EXISTS candidates (
                    candidate_id TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    revision INTEGER NOT NULL DEFAULT 1,
                    kind TEXT NOT NULL,
                    claim TEXT NOT NULL,
                    ta_lif TEXT NOT NULL DEFAULT '',
                    tafsil TEXT NOT NULL DEFAULT '',
                    mathal TEXT NOT NULL DEFAULT '',
                    mathal_limits TEXT NOT NULL DEFAULT '',
                    bayan TEXT NOT NULL DEFAULT '',
                    terms_json TEXT NOT NULL DEFAULT '{}',
                    input_ids TEXT NOT NULL DEFAULT '[]',
                    flags_json TEXT NOT NULL DEFAULT '{}',
                    verify_status TEXT,
                    verify_json TEXT,
                    furqan_status TEXT,
                    furqan_json TEXT,
                    disposition TEXT,
                    settled INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY (session_id, candidate_id)
                );
                CREATE TABLE IF NOT EXISTS shura_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    candidate_id TEXT,
                    critic_id TEXT NOT NULL,
                    verdict TEXT NOT NULL,
                    objections_json TEXT NOT NULL,
                    blocking INTEGER NOT NULL,
                    is_external INTEGER NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS candidate_loops (
                    session_id TEXT NOT NULL,
                    candidate_id TEXT NOT NULL,
                    loop_id TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    PRIMARY KEY (session_id, candidate_id, loop_id)
                );
                CREATE TABLE IF NOT EXISTS outputs (
                    output_id TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    candidate_id TEXT,
                    otype TEXT NOT NULL,
                    disposition TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    PRIMARY KEY (session_id, output_id)
                );
                CREATE TABLE IF NOT EXISTS tawaqquf_register (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    candidate_id TEXT,
                    input_id TEXT,
                    reason TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS event_log (
                    seq INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    stage TEXT NOT NULL,
                    action TEXT NOT NULL,
                    detail_json TEXT NOT NULL,
                    ts TEXT NOT NULL
                );
                """
            )

    def _log(self, session_id: str, stage: str, action: str, detail: dict) -> None:
        with self._conn() as c:
            c.execute(
                "INSERT INTO event_log (session_id, stage, action, detail_json, ts) VALUES (?,?,?,?,?)",
                (session_id, stage, action, json.dumps(detail, ensure_ascii=False), _now()),
            )

    def _get_session(self, session_id: str) -> dict[str, Any]:
        with self._conn() as c:
            r = c.execute("SELECT * FROM sessions WHERE session_id=?", (session_id,)).fetchone()
        if not r:
            raise MufakkiraError(f"Session not found: {session_id!r} (run 'init' first)")
        d = dict(r)
        d["g0_passed"] = bool(d["g0_passed"])
        d["open_to_refutation"] = bool(d["open_to_refutation"])
        d["open_to_shura"] = bool(d["open_to_shura"])
        return d

    def _set_stage(self, session_id: str, stage: str) -> None:
        with self._conn() as c:
            c.execute("UPDATE sessions SET stage=?, updated_at=? WHERE session_id=?",
                      (stage, _now(), session_id))

    def _require_g0(self, session_id: str) -> dict[str, Any]:
        s = self._get_session(session_id)
        if not s["g0_passed"]:
            raise GateBlockedError(
                f"G0 (sadr openness/readiness gate) has NOT passed for session {session_id}. "
                "Pre-cognitive stages cannot be bypassed: run 't0' (Tazkiya & Sadr-Sharh recovery) "
                "and set open_to_refutation=true and open_to_shura=true."
            )
        return s

    def _get_candidate(self, session_id: str, candidate_id: str) -> dict[str, Any]:
        with self._conn() as c:
            r = c.execute("SELECT * FROM candidates WHERE session_id=? AND candidate_id=?",
                          (session_id, candidate_id)).fetchone()
        if not r:
            raise MufakkiraError(f"Candidate {candidate_id!r} not found in session {session_id}")
        d = dict(r)
        d["terms"] = json.loads(d.pop("terms_json") or "{}")
        d["input_ids"] = json.loads(d.pop("input_ids") or "[]")
        d["flags"] = json.loads(d.pop("flags_json") or "{}")
        d["verify"] = json.loads(d["verify_json"]) if d.get("verify_json") else None
        d["furqan"] = json.loads(d["furqan_json"]) if d.get("furqan_json") else None
        return d

    def _save_candidate(self, d: dict[str, Any]) -> None:
        with self._conn() as c:
            c.execute(
                """UPDATE candidates SET revision=?, kind=?, claim=?, ta_lif=?, tafsil=?, mathal=?,
                   mathal_limits=?, bayan=?, terms_json=?, input_ids=?, flags_json=?, verify_status=?,
                   verify_json=?, furqan_status=?, furqan_json=?, disposition=?, settled=?, updated_at=?
                   WHERE session_id=? AND candidate_id=?""",
                (
                    d["revision"], d["kind"], d["claim"], d["ta_lif"], d["tafsil"], d["mathal"],
                    d["mathal_limits"], d["bayan"], json.dumps(d["terms"], ensure_ascii=False),
                    json.dumps(d["input_ids"]), json.dumps(d["flags"], ensure_ascii=False),
                    d.get("verify_status"), json.dumps(d.get("verify"), ensure_ascii=False) if d.get("verify") is not None else None,
                    d.get("furqan_status"), json.dumps(d.get("furqan"), ensure_ascii=False) if d.get("furqan") is not None else None,
                    d.get("disposition"), 1 if d.get("settled") else 0, _now(),
                    d["session_id"], d["candidate_id"],
                ),
            )

    def _get_input(self, session_id: str, input_id: str) -> dict[str, Any]:
        with self._conn() as c:
            r = c.execute("SELECT * FROM inputs WHERE session_id=? AND input_id=?",
                          (session_id, input_id)).fetchone()
        if not r:
            raise MufakkiraError(f"Input {input_id!r} not found in session {session_id}")
        d = dict(r)
        d["verified"] = bool(d["verified"])
        d["verse_keys"] = json.loads(d["verse_keys"] or "[]")
        d["tags"] = json.loads(d["tags"] or "[]")
        d["meta"] = json.loads(d["meta_json"] or "{}")
        return d

    # ------------------------------------------------------------------
    # S0: Session init, G0 gate, T0 recovery (L0 loop)
    # ------------------------------------------------------------------
    def new_session(self, goal: str, intention: str, open_to_refutation: bool = True,
                    open_to_shura: bool = True, author_id: str = "default-author",
                    session_id: str | None = None) -> dict[str, Any]:
        sid = session_id or f"S-{uuid.uuid4().hex[:8]}"
        g0 = check_g0(intention, open_to_refutation, open_to_shura)
        now = _now()
        with self._conn() as c:
            c.execute(
                "INSERT INTO sessions VALUES (?,?,?,?,?,?,?,?,?,?)",
                (sid, author_id, goal, intention, int(open_to_refutation), int(open_to_shura),
                 int(g0["passed"]), "S1_READY" if g0["passed"] else "S0_TAZKIYA_REQUIRED", now, now),
            )
        self._log(sid, "S0", "new_session_g0", {"g0_passed": g0["passed"], "goal": goal})
        out = {
            "session_id": sid, "stage": "S1_READY" if g0["passed"] else "S0_TAZKIYA_REQUIRED",
            "g0": g0, "author_id": author_id, "db_path": self.db_path,
        }
        if not g0["passed"]:
            lres = self.loops.record_event(sid, "L0", "G0 failed at session init", evidence_items=[],
                                           note="Initial sadr hygiene gate failed")
            out["L0_loop"] = lres
        return out

    def t0_recovery(self, session_id: str, action_note: str, intention: str | None = None,
                    open_to_refutation: bool | None = None,
                    open_to_shura: bool | None = None,
                    hygiene_evidence: list[str] | None = None) -> dict[str, Any]:
        s = self._get_session(session_id)
        new_int = intention if intention is not None else s["intention"]
        otr = s["open_to_refutation"] if open_to_refutation is None else bool(open_to_refutation)
        ots = s["open_to_shura"] if open_to_shura is None else bool(open_to_shura)
        g0 = check_g0(new_int, otr, ots)
        with self._conn() as c:
            c.execute(
                "UPDATE sessions SET intention=?, open_to_refutation=?, open_to_shura=?, g0_passed=?, stage=?, updated_at=? WHERE session_id=?",
                (new_int, int(otr), int(ots), int(g0["passed"]), "S1_READY" if g0["passed"] else "S0_TAZKIYA_REQUIRED", _now(), session_id),
            )
        lres = self.loops.record_event(
            session_id, "L0", f"T0 recovery: {action_note[:80]}",
            evidence_items=hygiene_evidence or [],
            structural_key=f"g0_open_ref={otr}&open_shura={ots}" if g0["passed"] and not s["g0_passed"] else "",
            note=action_note,
        )
        self._log(session_id, "S0", "t0_recovery", {"g0_passed": g0["passed"], "action": action_note})
        return {
            "session_id": session_id, "g0": g0,
            "stage": "S1_READY" if g0["passed"] else "S0_TAZKIYA_REQUIRED",
            "L0_loop": lres,
            "tafsir_source_note": "Q 39:22 (sharh al-sadr), Q 91:9 (tazkiya), Q 83:14 (ran); Ghazali mirror polish metaphor.",
        }

    # ------------------------------------------------------------------
    # S1: Intake (I1-I5), Tabyin (49:6), Tawaqquf (W1)
    # ------------------------------------------------------------------
    def ingest(self, session_id: str, kind: str, summary: str,
               verse_keys: str | None = None, evidence_receipts: list[dict] | None = None,
               observation_method: str = "", taqlid_basis: bool = False,
               tajriba_repeats: int = 0, tags: list[str] | None = None,
               masum_claim: bool = False, caller_arabic: str | None = None) -> dict[str, Any]:
        self._require_g0(session_id)
        ik = parse_enum(InputKind, kind, "input kind").value
        tags = list(tags or [])
        evidence_receipts = evidence_receipts or []
        vkeys: list[str] = []
        meta: dict[str, Any] = {}
        warnings: list[str] = []

        verified = False
        premise_cap = "ZANNI"

        if ik == InputKind.I1_WAHY.value:
            if not verse_keys:
                raise ValueError("I1_WAHY requires verse_keys (e.g. '2:30-31' or '55:4') — Arabic is fetched from verified provider, never typed by caller")
            fetched = self.quran.get_many(verse_keys, offline=self.offline)
            vkeys = [r["verse_key"] for r in fetched]
            # CRITICAL: Arabic text is NOT stored in DB — only verse_keys. Materialized at report time.
            verified = True
            premise_cap = "WAHY_VERIFIED"
            meta["arabic_retrieval"] = "verbatim from QuranProvider at render time (never caller-supplied)"
            if caller_arabic:
                warnings.append("caller_arabic parameter ignored: Mufakkira never accepts caller-typed Arabic as Quran revelation text (injection-proof design).")
            meta["verse_locators"] = [f"Q {k}" for k in vkeys]
        elif ik == InputKind.I2_SENSE.value:
            if not observation_method:
                warnings.append("observation_method missing — empirical input recorded as low-grade observation (cap ZANNI) until method & conditions specified (Nazar/Tajriba discipline, 88:17).")
                premise_cap = "ZANNI"
            elif tajriba_repeats >= 2 or evidence_receipts:
                premise_cap = "TAJRIBI"
                verified = True
                meta["tajriba_repeats"] = tajriba_repeats
                meta["observation_method"] = observation_method
            else:
                premise_cap = "TAJRIBI"
                verified = False
                warnings.append("Single observation with method recorded: grade TAJRIBI single-trial (premise ceiling ZANN — induction over finite observations is zanni in strict falsafi terms).")
            meta["observation_method"] = observation_method
            meta["tajriba_repeats"] = tajriba_repeats
        elif ik == InputKind.I3_FITRA_HABIT.value:
            if taqlid_basis:
                tags.append("taqlid_2_170_flag")
                premise_cap = "MASHHUR"
                warnings.append("Basis flagged as inherited custom/forefathers without independent audit — tagged taqlid risk (Q 2:170). Cannot ground Qati by itself.")
            else:
                premise_cap = "MAQBUL"
            meta["taqlid_basis"] = bool(taqlid_basis)
        elif ik == InputKind.I4_KHABAR.value:
            # 49:6 fa-tabayyanu check: require real receipt(s) with source + content
            valid_receipts = []
            for r in evidence_receipts:
                src = str(r.get("source_ref") or r.get("url") or "").strip()
                quote = str(r.get("quote") or r.get("locator") or "").strip()
                if src and quote:
                    valid_receipts.append({"source_ref": src, "quote": quote, "url": r.get("url"), "verified": bool(r.get("verified", True))})
            if valid_receipts and len(evidence_receipts) >= 1 and all(r.get("verified", True) is not False for r in valid_receipts):
                # Even verified testimony is zanni in strict falsafi terms (non-mutawatir khabar)
                verified = True
                premise_cap = "MAQBUL"
                meta["tabyin_receipts"] = valid_receipts
            else:
                verified = False
                premise_cap = "ZANNI"
                tags.append("unverified_khabar_49_6")
                warnings.append("Khabar is UNVERIFIED (Q 49:6 fa-tabayyanu): routed to W1 Tawaqquf and opens L4 evidence loop. Cannot ground Qati or pass into action.")
        elif ik == InputKind.I5_INNER.value:
            # Non-mas'um tag ALWAYS enforced (Ibn Ashur on 42:51)
            premise_cap = "MUTAKHAYYAL"
            meta["masum"] = False
            meta["non_masum_tag"] = "NON_MASUM_INNER (Q 42:51; Ibn Ashur: non-uniform, unregulated inner inspiration / dream / waswas)"
            if masum_claim:
                warnings.append("Caller claimed inner input is 'masum'/infallible wahy: REJECTED automatically. Post-prophetic human inner inputs are non-masum and unregulated (Ibn Ashur on 42:51; Q 33:40).")
                tags.append("masum_claim_rejected_f1_risk")
                meta["masum_claim_rejected"] = True
            warnings.append("Inner input (dream/ilham/sudden insight/waswas) tagged NON_MAS'UM. Valid as raw inner phenomenon to examine via Ta'bir (L8) and F3/F4 — never binding revelation.")

        # Save (without any Quran Arabic strings!)
        with self._conn() as c:
            cnt = c.execute("SELECT COUNT(*) FROM inputs WHERE session_id=?", (session_id,)).fetchone()[0]
            iid = f"IN{cnt + 1}"
            c.execute(
                "INSERT INTO inputs VALUES (?,?,?,?,?,?,?,?,?,?)",
                (iid, session_id, ik, str(summary), json.dumps(vkeys), json.dumps(tags),
                 int(verified), premise_cap, json.dumps(meta, ensure_ascii=False), _now()),
            )

        # Store in Khayal/Hafiza memory with inherited epistemic label (provenance-preserving)
        mem_label = {
            "I1_WAHY": "QATI", "I2_SENSE": "EMPIRICAL_RECEIPT" if verified else "ZANN",
            "I3_FITRA_HABIT": "ZANN", "I4_KHABAR": "ZANN" if verified else "UNVERIFIED_KHABAR",
            "I5_INNER": "NON_MASUM_INNER",
        }[ik]
        mem = self.memory.remember(
            title=f"{iid}: {str(summary)[:70]}", content=str(summary), kind="KHAYAL_FORM" if ik in ("I2_SENSE", "I5_INNER") else "CASE",
            tags=",".join(tags), source_ref=f"session:{session_id}/{iid}" + (f" verses:{','.join(vkeys)}" if vkeys else ""),
            epistemic_label=mem_label, session_id=session_id,
        )

        loops_opened = []
        tawaqquf_item = None
        if ik == InputKind.I4_KHABAR.value and not verified:
            tawaqquf_item = self._add_tawaqquf(session_id, reason=f"Unverified khabar {iid} held at W1 Tawaqquf (49:6, 17:36)", input_id=iid)
            lres = self.loops.record_event(session_id, "L4", f"Unverified khabar {iid} intake",
                                          evidence_items=[f"input:{iid}"], note="L4 evidence loop opened by unverified khabar")
            loops_opened.append("L4")
        if ik == InputKind.I5_INNER.value:
            loops_opened.append("L8-note: Ta'bir calibration available/required if interpreting symbolically")

        self._set_stage(session_id, "S1_INTAKE_COMPLETE")
        self._log(session_id, "S1", "ingest", {"input_id": iid, "kind": ik, "verified": verified, "premise_cap": premise_cap})

        # Plugin intake hook (additive warnings/blocks only)
        p_out = self.plugins.run_hook("intake", {
            "session_id": session_id, "input_id": iid, "kind": ik,
            "summary": summary, "tags": tags, "premise_cap": premise_cap,
        })

        return {
            "input_id": iid, "session_id": session_id, "kind": ik, "summary": summary,
            "verse_keys": vkeys, "verified": verified, "premise_cap": premise_cap,
            "tags": tags, "meta": meta, "warnings": warnings,
            "memory_provenance": mem, "loops_opened": loops_opened,
            "tawaqquf_register_entry": tawaqquf_item,
            "plugin_intake": p_out,
            "sources": "Q 49:6, 17:36, 42:51, 2:170, 96:1-5, 88:17; Ibn Ashur (2:31, 42:51, 55:4), Fakhr al-Razi (17:36), Ibn Sina (S2 faculties)",
        }

    def verify_khabar(self, session_id: str, input_id: str,
                      evidence_receipts: list[dict], note: str = "") -> dict[str, Any]:
        """L4 closure helper: supply tabyin evidence for a previously unverified I4 khabar."""
        s = self._get_session(session_id)
        rec = self._get_input(session_id, input_id)
        valid = []
        for r in evidence_receipts or []:
            src = str(r.get("source_ref") or r.get("url") or "").strip()
            q = str(r.get("quote") or r.get("locator") or "").strip()
            if src and q:
                valid.append({"source_ref": src, "quote": q, "url": r.get("url"), "verified": bool(r.get("verified", True))})
        if not valid:
            return {"ok": False, "message": "verify_khabar requires evidence_receipts each with non-empty source_ref (or url) AND quote (or locator). Judgment remains suspended (W1 Tawaqquf, Q 17:36).", "input": rec}
        meta = rec["meta"]
        meta["tabyin_receipts"] = valid
        meta["verification_note"] = note
        tags = [t for t in rec["tags"] if t != "unverified_khabar_49_6"]
        with self._conn() as c:
            c.execute("UPDATE inputs SET verified=1, premise_cap='MAQBUL', tags=?, meta_json=? WHERE session_id=? AND input_id=?",
                      (json.dumps(tags), json.dumps(meta, ensure_ascii=False), session_id, input_id))
        # L4 novelty event: genuinely new evidence items!
        ev_items = [r["source_ref"] for r in valid]
        lres = self.loops.record_event(session_id, "L4", f"Tabyin evidence added for {input_id}",
                                       evidence_items=ev_items, note=note)
        self._log(session_id, "S1", "verify_khabar_L4", {"input_id": input_id, "receipts": len(valid)})
        return {
            "ok": True, "input_id": input_id, "verified": True, "premise_cap": "MAQBUL",
            "still_zanni_note": "Verified testimony passes 49:6 tabyin for khabar acceptance, but non-mutawatir report still carries ZANN ceiling for inferential certainty (Fakhr al-Razi).",
            "L4_event": lres,
        }

    def _add_tawaqquf(self, session_id: str, reason: str, candidate_id: str | None = None,
                      input_id: str | None = None) -> dict[str, Any]:
        with self._conn() as c:
            cur = c.execute(
                "INSERT INTO tawaqquf_register (session_id, candidate_id, input_id, reason, created_at) VALUES (?,?,?,?,?)",
                (session_id, candidate_id, input_id, reason, _now()),
            )
            rid = cur.lastrowid
        return {"tawaqquf_id": rid, "session_id": session_id, "candidate_id": candidate_id,
                "input_id": input_id, "reason": reason, "node": "W1 Tawaqquf (Q 17:36; Fakhr al-Razi)"}

    # ------------------------------------------------------------------
    # S2 recall (L1 loop) & S3-S4 Creative Synthesis Workshop
    # ------------------------------------------------------------------
    def recall(self, session_id: str, query: str, limit: int = 6) -> dict[str, Any]:
        self._require_g0(session_id)
        res = self.memory.recall(query, limit=limit)
        ev_items = [f"memory:{r['memory_id']}" for r in res["results"]]
        lres = None
        if ev_items:
            lres = self.loops.record_event(session_id, "L1", f"Directed recall for '{query[:40]}'",
                                           evidence_items=ev_items, note=f"Retrieved {len(ev_items)} memory forms")
        self._log(session_id, "S2", "recall_L1", {"query": query, "count": res["count"]})
        return {**res, "L1_loop": lres}

    def remember_note(self, title: str, content: str, kind: str = "LESSON",
                      tags: str = "", source_ref: str = "", epistemic_label: str = "ZANN") -> dict[str, Any]:
        return self.memory.remember(title, content, kind=kind, tags=tags,
                                    source_ref=source_ref, epistemic_label=epistemic_label)

    def synthesize(self, session_id: str, kind: str, claim: str,
                   ta_lif: str, tafsil: list[str] | str,
                   bayan: str, input_ids: list[str] | None = None,
                   mathal: str = "", mathal_limits: str = "",
                   terms: dict[str, str] | None = None,
                   rework_of: str | None = None,
                   ta_bir_note: str = "",
                   intent_mode: str = "tafakkur",
                   flags: dict[str, Any] | None = None) -> dict[str, Any]:
        s = self._require_g0(session_id)
        ck = parse_enum(CandKind, kind, "candidate kind").value
        input_ids = list(input_ids or [])
        terms = dict(terms or {})
        flags = dict(flags or {})

        if not input_ids:
            with self._conn() as c:
                cnt = c.execute("SELECT COUNT(*) FROM inputs WHERE session_id=?", (session_id,)).fetchone()[0]
            if cnt == 0:
                raise GateBlockedError("S3-S4 synthesis requires at least one S1 input (or recalled prior case). Stage order I->S1->S2->S3 cannot be skipped.")
        else:
            for iid in input_ids:
                self._get_input(session_id, iid)  # validates ownership

        if isinstance(tafsil, list):
            tafsil_str = "; ".join(str(x) for x in tafsil)
            tafsil_parts = [str(x) for x in tafsil if str(x).strip()]
        else:
            tafsil_str = str(tafsil)
            tafsil_parts = [p.strip() for p in tafsil_str.split(";") if p.strip()]

        if not str(ta_lif).strip() or len(tafsil_parts) < 2:
            raise ValueError("Creative workshop requires BOTH ta_lif (novel composition description) AND tafsil with >=2 distinct parts (list or ';'-separated string). This enforces Ta'lif <-> Tafsil completeness (L2).")

        warnings = []
        unbounded_analogy = bool(str(mathal).strip()) and not str(mathal_limits).strip()
        if unbounded_analogy:
            warnings.append("Mathal given WITHOUT mathal_limits: unbounded analogy fails the 13:17 foam/boundary test — Track B D2 will fail until limits of resemblance are stated.")

        # Inherit from_dream_or_symbol flag if I5 input linked and not pure aesthetic craft
        from_dream = bool(flags.get("from_dream_or_symbol", False))
        for iid in input_ids:
            rec = self._get_input(session_id, iid)
            if rec["kind"] == InputKind.I5_INNER.value and ck != CandKind.CRAFT.value:
                from_dream = True

        # Masum-claim escalation to F1 check
        flags["from_dream_or_symbol"] = from_dream
        flags["unbounded_analogy"] = unbounded_analogy
        for k_f1 in ("claims_new_wahy", "non_masum_as_law", "personal_yaqin_as_legislation", "tanzih_violation"):
            flags[k_f1] = bool(flags.get(k_f1, False))
        if any(self._get_input(session_id, iid)["meta"].get("masum_claim_rejected") for iid in input_ids):
            flags["non_masum_as_law"] = True

        equivocation_flag = False
        prev_cid = None
        revision = 1
        if rework_of:
            prev = self._get_candidate(session_id, rework_of)
            prev_cid = rework_of
            revision = int(prev["revision"]) + 1
            old_terms = prev.get("terms", {})
            for tk, tv in terms.items():
                if tk in old_terms and str(old_terms[tk]).strip() != str(tv).strip():
                    equivocation_flag = True
            # Also flag unchanged definitions if conflicting? Unchanged is good!
        if flags.get("terms_changed_between_premises"):
            equivocation_flag = True

        # Auto L2 micro-loop event (composition-decomposition)
        comp_key = "|".join(sorted(tafsil_parts))
        l2_ev = self.loops.record_event(
            session_id, "L2", f"Synthesize {ck}: {claim[:60]}",
            evidence_items=input_ids,
            structural_key=comp_key,
            note=f"Ta'lif parts count {len(tafsil_parts)}; rework_of={rework_of or 'none'}",
        )

        self._set_stage(session_id, "S3_S4_WORKSHOP")
        with self._conn() as c:
            cnt = c.execute("SELECT COUNT(*) FROM candidates WHERE session_id=?", (session_id,)).fetchone()[0]
            # If rework_of given, version suffix so prior version stays auditable
            cid = f"{prev_cid}_r{revision}" if prev_cid else f"C{cnt + 1}"
            now = _now()
            c.execute(
                """INSERT INTO candidates (candidate_id, session_id, revision, kind, claim, ta_lif, tafsil,
                   mathal, mathal_limits, bayan, terms_json, input_ids, flags_json, created_at, updated_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (cid, session_id, revision, ck, str(claim), str(ta_lif), tafsil_str, str(mathal),
                 str(mathal_limits), str(bayan), json.dumps(terms, ensure_ascii=False),
                 json.dumps(input_ids), json.dumps({**flags, "equivocation_flag": equivocation_flag,
                                                    "intent_mode": str(intent_mode).lower(),
                                                    "ta_bir_note": ta_bir_note}, ensure_ascii=False), now, now),
            )
            if rework_of:
                c.execute("UPDATE candidates SET settled=0 WHERE session_id=? AND candidate_id=?",
                          (session_id, prev_cid))

        self._log(session_id, "S3-S4", "synthesize", {"candidate_id": cid, "kind": ck, "l2_new": l2_ev.get("is_new_basis")})
        p_out = self.plugins.run_hook("verify", {
            "phase": "post_synthesis", "session_id": session_id, "candidate_id": cid,
            "claim": claim, "kind": ck, "mathal": mathal, "mathal_limits": mathal_limits,
        })
        return {
            "candidate_id": cid, "session_id": session_id, "kind": ck, "revision": revision,
            "rework_of": prev_cid, "claim": claim, "from_dream_or_symbol": from_dream,
            "unbounded_analogy": unbounded_analogy, "equivocation_flag": equivocation_flag,
            "intent_mode": str(intent_mode).lower(),
            "L2_creative_loop": l2_ev,
            "warnings": warnings,
            "plugin_workshop_notes": p_out,
            "next_step": "Run 'verify' (Track A for PROPOSITION, Track B for SYMBOL/CRAFT) before 'furqan'.",
        }

    # ------------------------------------------------------------------
    # Premise provenance capper
    # ------------------------------------------------------------------
    def _normalize_premises(self, session_id: str, premises: list[Any]) -> tuple[list[dict], dict[str, Any]]:
        norm: list[dict] = []
        meta = {
            "grade_caps_applied": [], "unverified_khabar_used": False,
            "uses_inner_non_masum_premise": False, "mushahada_present": False,
        }
        for idx, p in enumerate(premises or []):
            if isinstance(p, str):
                item = {"text": p, "grade": "ZANNI", "input_id": None, "formal": None, "repeats": 0}
            elif isinstance(p, dict):
                item = {
                    "text": str(p.get("text", "")),
                    "grade": str(p.get("grade", "ZANNI")).upper(),
                    "input_id": p.get("input_id"),
                    "formal": p.get("formal"),
                    "repeats": int(p.get("repeats", 0) or 0),
                }
                if item["grade"] not in PremiseGrade.__members__:
                    raise ValueError(f"Unknown premise grade {item['grade']!r}; allowed {[e.value for e in PremiseGrade]}")
            else:
                raise ValueError(f"Premise {idx} must be string or dict")

            req_grade = item["grade"]
            cap_note = None
            if item["input_id"]:
                irec = self._get_input(session_id, item["input_id"])
                ik = irec["kind"]
                if ik == InputKind.I1_WAHY.value:
                    capped = "WAHY_VERIFIED"
                    item["role"] = "revealed_criterion_citation"
                elif ik == InputKind.I2_SENSE.value:
                    capped = irec["premise_cap"]  # TAJRIBI or ZANNI
                elif ik == InputKind.I3_FITRA_HABIT.value:
                    capped = irec["premise_cap"]  # MASHHUR (taqlid) or MAQBUL
                elif ik == InputKind.I4_KHABAR.value:
                    if not irec["verified"]:
                        capped = "ZANNI"
                        meta["unverified_khabar_used"] = True
                        meta["unverified_input_ids"].append(item["input_id"]) if "unverified_input_ids" in meta else meta.update(unverified_input_ids=[item["input_id"]])
                    else:
                        capped = "MAQBUL"
                elif ik == InputKind.I5_INNER.value:
                    capped = "MUTAKHAYYAL"
                    meta["uses_inner_non_masum_premise"] = True
                else:
                    capped = "ZANNI"

                order = [g.value for g in PremiseGrade]
                # Define strength ranking for capping (cap can only go down in epistemic strength)
                strength = {
                    "WAHY_VERIFIED": 10, "BURHANI": 9, "TAJRIBI": 7, "MUSHAHADA": 6,
                    "MAQBUL": 5, "MASHHUR": 4, "MUTAKHAYYAL": 3, "ZANNI": 2,
                    "WAHM_ESTIMATE": 1, "SOPHISTICAL": -5, "WASWAS": -10,
                }
                # Special: allow caller to request LOWER grade than input cap (humility), never HIGHER
                # Except I1_WAHY always locks to WAHY_VERIFIED when explicitly cited as criterion citation
                if ik == InputKind.I1_WAHY.value:
                    capped = "WAHY_VERIFIED"
                else:
                    capped = req_grade if strength[req_grade] <= strength[capped] else capped
                if req_grade != capped:
                    cap_note = f"Premise linked to {item['input_id']} ({ik}) capped from {req_grade} to {capped} by provenance rules."
                    meta["grade_caps_applied"].append(cap_note)
            if item["grade"] == "MUSHAHADA" or item["grade"] == "WAHM_ESTIMATE":
                # Guard against caller naming a linked inner/empirical thing MUSHAHADA: only allow if explicit non-input mushahada or I5 inner explicitly claimed witnessed inner state
                if item["grade"] == "MUSHAHADA":
                    meta["mushahada_present"] = True
            if item["grade"] in ("WAHM_ESTIMATE",):
                meta["wahm_estimation_used"] = True

            if cap_note:
                item["cap_note"] = cap_note
            if item.get("input_id") or cap_note:
                item["requested_grade"] = req_grade
                item["grade"] = capped
            norm.append(item)
        return norm, meta

    # ------------------------------------------------------------------
    # S5: Verification — Track A (R1-R5) and Track B (D1-D2)
    # ------------------------------------------------------------------
    def verify(self, session_id: str, candidate_id: str, track: str = "auto",
               premises: list[Any] | None = None,
               syllogism: dict | list | None = None,
               prop: dict | None = None, claim_formal: Any | None = None,
               inference_mode: str = "DEDUCTIVE",
               direct_text_only: bool = False,
               personal_inner_only: bool = False,
               non_legislative: bool = True,
               track_b: dict | None = None,
               macro_consistency_ok: bool = True,
               micro_maqasid_note: str = "", macro_nazm_note: str = "") -> dict[str, Any]:
        self._require_g0(session_id)
        cand = self._get_candidate(session_id, candidate_id)
        ck = cand["kind"]
        track = str(track or "auto").upper()
        if track == "AUTO":
            track = "A" if ck == CandKind.PROPOSITION.value else "B"
        if ck == CandKind.PROPOSITION.value and track == "B":
            raise ValueError("PROPOSITION candidates (truth claims) must use Track A (or BOTH). Track B alone is for art/parable/craft — this is Ibn Rushd's discourse-type guard.")

        norm_premises, pmeta = self._normalize_premises(session_id, premises or [])
        if not norm_premises:
            raise ValueError("verify requires at least one premise (string or dict with text/grade/input_id).")

        # If linked I5 inner input on proposition, trigger dream/symbol calibration gate F3
        if pmeta["uses_inner_non_masum_premise"] and ck != CandKind.CRAFT.value:
            cand["flags"]["from_dream_or_symbol"] = True

        # Plugin verify hook (additive strictness)
        p_out = self.plugins.run_hook("verify", {
            "phase": "pre_verify", "session_id": session_id, "candidate_id": candidate_id,
            "claim": cand["claim"], "kind": ck, "premises": norm_premises,
        })
        plugin_extra_fail = bool(p_out.get("extra_failures") or p_out.get("blocks"))

        open_new_loops: list[dict[str, Any]] = []
        verification: dict[str, Any] = {
            "candidate_id": candidate_id, "kind": ck, "track": track,
            "premises": norm_premises, "premise_meta": pmeta,
            "inference_mode": str(inference_mode).upper(),
            "direct_text_only": bool(direct_text_only),
            "personal_inner_only": bool(personal_inner_only),
            "non_legislative": bool(non_legislative),
            "intent_mode": cand["flags"].get("intent_mode", "tafakkur"),
            "plugin_verify": p_out,
            "track_a": None, "track_b": None,
        }

        # ---- TRACK A ----
        ta_status = None
        if track in ("A", "BOTH"):
            if cand["flags"].get("intent_mode") == "fakkara":
                verification["track_a_warning_r1"] = "Declared intent_mode='fakkara' (Form II scheming, Q 74:18) — flagged as pathology P1, not tafakkur (Form V). Routed to F2 motive check."
            formal_res = check_formal(
                premises_formal=[p["formal"] for p in norm_premises if p.get("formal") is not None] if all(p.get("formal") is not None for p in norm_premises) else ((prop or {}).get("premises") if prop else None),
                conclusion_formal=(claim_formal if claim_formal is not None else (prop or {}).get("conclusion") if prop else None),
                syllogism=syllogism,
                known_formal_claims=self._known_o1_formal_claims(session_id),
            )

            grades = [p["grade"] for p in norm_premises]
            invalid_grades = [g for g in grades if g in {x.value for x in INVALID_PREMISE_GRADES}]
            equiv = bool(cand["flags"].get("equivocation_flag"))

            R2 = {
                "step": "R2 Premise audit ('ilm vs zann, Q 17:36)",
                "grades": grades, "grade_caps_applied": pmeta["grade_caps_applied"],
                "unverified_khabar_used": pmeta["unverified_khabar_used"],
            }
            R4 = {
                "step": "R4 Mantiq / Mihakk Gate (form + premise grade)",
                "formal_checked": formal_res.get("checked"), "form_valid": formal_res.get("valid"),
                "premises_consistent": formal_res.get("premises_consistent"),
                "equivocation_flag": equiv, "invalid_premise_grades": invalid_grades,
                "details": formal_res,
            }
            ikhtilaf = bool(formal_res.get("ikhtilaf_with_known")) or (not macro_consistency_ok)
            R5 = {
                "step": "R5 Tadabbur macro-naẓm consistency (Q 4:82)",
                "ikhtilaf_detected": ikhtilaf, "ikhtilaf_with_known_o1": formal_res.get("ikhtilaf_with_known"),
                "micro_maqasid_note": micro_maqasid_note, "macro_nazm_note": macro_nazm_note,
                "attribution": "Ibn Ashur two levels of tadabbur (details->maqasid; whole->source coherence/nazm); Q 4:82",
            }
            if not micro_maqasid_note or not macro_nazm_note:
                verification.setdefault("warnings", []).append("R5 advisory: supply micro_maqasid_note and macro_nazm_note for full Ibn Ashur two-level tadabbur trace (engine formal consistency check still ran on formalized claims).")

            imode = str(inference_mode).upper()
            if plugin_extra_fail:
                ta_status = "FAIL_PLUGIN_CHECK"
                reason = f"Extension plugin failed verification: {p_out.get('extra_failures') or p_out.get('blocks')}"
            elif pmeta["unverified_khabar_used"]:
                ta_status = "FAIL_EVIDENCE_UNVERIFIED"
                reason = "Unverified I4 khabar used as premise without tabyin verification (Q 49:6, 17:36). Route through W1 Tawaqquf / L4."
            elif invalid_grades or equiv or (formal_res.get("premises_consistent") is False):
                ta_status = "FAIL_MANTIQ"
                reason = f"Mantiq hard failure: invalid premise grades {invalid_grades}, equivocation={equiv}, or contradictory premises."
            elif imode == "DEDUCTIVE" and formal_res.get("checked") and formal_res.get("valid") is False:
                ta_status = "FAIL_MANTIQ"
                reason = "Formal deductive proof invalid (see counterexample). Loop L5 back to M2 Tafsil / tajrid."
            elif imode in ("INDUCTIVE", "ABDUCTIVE") and formal_res.get("checked") and formal_res.get("valid") is False:
                # Explicit non-deductive inference: deductive invalidity is expected, capped at ZANN
                ta_status = "PASS_PROVISIONAL_ZANN"
                reason = f"Declared non-deductive inference ({imode}); deductive non-entailment recorded and conclusion capped at ZANN."
            elif ikhtilaf:
                ta_status = "FAIL_CONSISTENCY_IKHTILAF"
                reason = "Macro ikhtilaf (contradiction with settled O1 knowledge or explicit inconsistency flag, Q 4:82) detected. Loop L6."
            elif direct_text_only and any(g == "WAHY_VERIFIED" for g in grades):
                ta_status = "PASS_QATI_ELIGIBLE"
                reason = "Direct verbatim Wahy restatement (caller attests zero inferential extrapolation beyond fetched ayah text; audit report shows exact Arabic + translation for inspection)."
            elif formal_res.get("checked") and formal_res.get("valid") is True and formal_res.get("premises_consistent") is not False:
                if all(g in ("WAHY_VERIFIED", "BURHANI") for g in grades):
                    if pmeta["mushahada_present"] or personal_inner_only:
                        ta_status = "PASS_PERSONAL_WITNESS"
                        reason = "Personal mushahada scope flagged — personal yaqin only, non-legislative (Q 2:260 Ibn Ashur)."
                    else:
                        ta_status = "PASS_QATI_ELIGIBLE"
                        reason = "Machine-verified formal entailment from Qati-eligible (WAHY_VERIFIED / BURHANI) consistent premises (Burhani Qiyas)."
                else:
                    ta_status = "PASS_PROVISIONAL_ZANN"
                    reason = "Form valid (qiyas sahih in form), but premises include non-Qati grades (TAJRIBI/MAQBUL etc.) — material conclusion ceiling is ZANN (qiyas sahih vs qiyas qat'i distinction)."
            else:
                # Unformalized natural-language premises OR personal mushahada
                if personal_inner_only and pmeta["mushahada_present"]:
                    ta_status = "PASS_PERSONAL_WITNESS"
                    reason = "Personal witnessed inner certainty declared (personal_inner_only + MUSHAHADA); non-legislative, non-transferable to others (produces O6 + personal testimony, not universal O1 legislation)."
                else:
                    ta_status = "PASS_PROVISIONAL_ZANN"
                    reason = formal_res.get("note") or "Natural-language premises not machine-formalized — recorded as attested nazar, disposition capped at ZANN (supply syllogism or propositional spec to attempt QATI)."

            # Personal inner witness guard: MUSHAHADA without formal proof and without personal_inner_only cannot claim public Qati
            if pmeta["mushahada_present"] and not personal_inner_only and ta_status == "PASS_QATI_ELIGIBLE":
                ta_status = "PASS_PROVISIONAL_ZANN"
                reason = "MUSHAHADA present without personal_inner_only=True: personal yaqin cannot be promoted to public universal QATI."

            verification["track_a"] = {"steps": {"R2": R2, "R4": R4, "R5": R5}, "status": ta_status, "reason": reason, "proof_form_valid": bool(formal_res.get("valid")) and formal_res.get("checked") is True}

            if ta_status == "FAIL_MANTIQ":
                lres = self.loops.record_event(session_id, "L5", f"R4 fail on {candidate_id}",
                                               evidence_items=[f"candidate:{candidate_id}", f"claim:{hashlib.sha256(cand['claim'].encode('utf-8')).hexdigest()[:12]}"],
                                               structural_key=json.dumps(formal_res.get("form") or "unformalized"),
                                               note=reason)
                open_new_loops.append({"loop_id": "L5", "reason": reason, "loop_event": lres})
            elif ta_status == "FAIL_EVIDENCE_UNVERIFIED":
                lres = self.loops.record_event(session_id, "L4", f"R2 evidence fail on {candidate_id}",
                                               evidence_items=[f"input:{i}" for i in (pmeta.get("unverified_input_ids") or [candidate_id])],
                                               note=reason)
                open_new_loops.append({"loop_id": "L4", "reason": reason, "loop_event": lres})
                self._add_tawaqquf(session_id, reason=reason, candidate_id=candidate_id)
            elif ta_status == "FAIL_CONSISTENCY_IKHTILAF":
                lres = self.loops.record_event(session_id, "L6", f"R5 ikhtilaf on {candidate_id}",
                                               evidence_items=[candidate_id, f"claimhash:{hashlib.sha256(cand['claim'].encode('utf-8')).hexdigest()[:12]}"],
                                               note=reason)
                open_new_loops.append({"loop_id": "L6", "reason": reason, "loop_event": lres})
            elif ta_status == "FAIL_PLUGIN_CHECK":
                lres = self.loops.record_event(session_id, "L4", f"Plugin verification fail on {candidate_id}",
                                               evidence_items=[candidate_id], note=reason)
                open_new_loops.append({"loop_id": "L4", "reason": reason, "loop_event": lres})

        # ---- TRACK B ----
        tb_pass = None
        if track in ("B", "BOTH"):
            tb = track_b or {}
            audience = str(tb.get("audience") or "").strip()
            medium = str(tb.get("medium") or "").strip()
            taswiya_note = str(tb.get("taswiya_note") or "").strip()
            benefit_note = str(tb.get("benefit_note") or "").strip()
            boundary_note = str(tb.get("boundary_note") or cand.get("mathal_limits") or "").strip()
            missing = []
            if not audience:
                missing.append("audience (who is this takhyil/address for — Ibn Rushd discourse fit, 29:43)")
            if not taswiya_note:
                missing.append("taswiya_note (proportion/form/beauty coherence — Q 87:2-3)")
            if not (benefit_note or boundary_note):
                missing.append("benefit_note (13:17 benefit vs foam) or boundary_note (non-literal limits)")
            if cand["flags"].get("unbounded_analogy"):
                missing.append("mathal_limits missing on Mathal — foam test (13:17) cannot be satisfied without stated analogy limits")
            tb_pass = not missing and not plugin_extra_fail
            verification["track_b"] = {
                "steps": {
                    "D1_audience_medium_fit": {"audience": audience, "medium": medium, "ok": bool(audience)},
                    "D2_design_gate_taswiya_taqdir_hidaya": {"taswiya_note": taswiya_note, "benefit_note": benefit_note, "boundary_note": boundary_note},
                },
                "passed": tb_pass, "missing": missing,
                "sources": "Q 29:43, 12:111, 87:2-3, 13:17, 59:2; Ibn Rushd (poetic premises, 3 discourses), Ikhwan (san'a), al-Farabi (takhyil)",
            }
            if not tb_pass:
                lres = self.loops.record_event(session_id, "L2", f"Track B D2 fail on {candidate_id}",
                                               evidence_items=[candidate_id], structural_key=str(audience) + str(taswiya_note),
                                               note=f"Redesign required: {missing}")
                open_new_loops.append({"loop_id": "L2", "reason": "Track B redesign loop: " + "; ".join(missing), "loop_event": lres})

        # Overall verify_status and ceiling computation
        if track == "A":
            vstatus = ta_status
        elif track == "B":
            vstatus = "PASS_TRACK_B" if tb_pass else "FAIL_TRACK_B_REDESIGN"
        else:  # BOTH
            if ta_status in ("PASS_QATI_ELIGIBLE", "PASS_PROVISIONAL_ZANN") and tb_pass:
                vstatus = ta_status
            elif not tb_pass:
                vstatus = "FAIL_TRACK_B_REDESIGN"
            else:
                vstatus = ta_status

        # Compute disposition ceiling (conservative & explicit)
        ceiling = self._compute_ceiling(cand, verification, vstatus)

        cand["verify_status"] = vstatus
        verification["disposition_ceiling"] = ceiling
        verification["claim_formal_stored"] = claim_formal if claim_formal is not None else ((prop or {}).get("conclusion") if prop else None)
        cand["verify"] = verification
        cand["furqan_status"] = None  # Must re-run Furqan after re-verification
        cand["furqan"] = None
        cand["settled"] = False
        self._save_candidate(cand)
        self._link_loops(session_id, candidate_id, open_new_loops)
        auto_exited = []
        if not vstatus.startswith("FAIL"):
            for lk in ("L2", "L4", "L5", "L6"):
                st = self.loops._get_row(session_id, lk)
                if st and st["status"] == "open" and self._loop_linked_to_candidate(session_id, candidate_id, lk):
                    er = self.loops.exit_loop(session_id, lk, "VERIFIED_CONVERGENCE",
                                              note=f"Verified re-run passed ({vstatus}); epistemic rework loop converged.")
                    if er.get("ok"):
                        auto_exited.append(lk)
        self._set_stage(session_id, "S5_VERIFICATION_DONE" if not vstatus.startswith("FAIL") else "S5_REWORK_LOOPS_OPEN")
        self._log(session_id, "S5", "verify", {"candidate_id": candidate_id, "track": track, "verify_status": vstatus, "ceiling": ceiling})

        return {
            "candidate_id": candidate_id, "track": track, "verify_status": vstatus,
            "disposition_ceiling": ceiling, "verification": verification,
            "candidate_loops_opened": open_new_loops,
            "candidate_loops_auto_exited_on_verified_rework": auto_exited,
            "next_step": (
                "Run 'furqan' (F1-F4) next — outputs require Furqan pass."
                if not vstatus.startswith("FAIL") else
                f"Verification is in rework state ({vstatus}). Resolve the listed loop(s) and run 'verify' again on a reworked candidate (or 'reopen-loop' after external exit). You may also use 'settle' with request_tawaqquf=true to suspend judgment safely."
            ),
        }

    def _compute_ceiling(self, cand: dict, verification: dict, vstatus: str) -> str:
        ck = cand["kind"]
        if vstatus == "PASS_QATI_ELIGIBLE" and ck == CandKind.PROPOSITION.value and not verification.get("personal_inner_only"):
            return Disposition.QATI.value
        if vstatus == "PASS_PERSONAL_WITNESS":
            return Disposition.QATI.value  # Personal witness path in settle -> O6 personal yaqin, non-legislative
        if ck in (CandKind.SYMBOL.value, CandKind.CRAFT.value):
            if verification.get("track_b", {}).get("passed"):
                return Disposition.TAKHYIL.value
            return Disposition.ZANN.value
        return Disposition.ZANN.value

    def _link_loops(self, session_id: str, candidate_id: str, loops: list[dict]) -> None:
        with self._conn() as c:
            for l in loops:
                c.execute(
                    "INSERT OR IGNORE INTO candidate_loops VALUES (?,?,?,?,?)",
                    (session_id, candidate_id, l["loop_id"], l["reason"][:400], _now()),
                )

    def _loop_linked_to_candidate(self, session_id: str, candidate_id: str, loop_id: str) -> bool:
        with self._conn() as c:
            r = c.execute("SELECT 1 FROM candidate_loops WHERE session_id=? AND candidate_id=? AND loop_id=?",
                          (session_id, candidate_id, loop_id)).fetchone()
        return r is not None

    def _candidate_unclosed_loops(self, session_id: str, candidate_id: str) -> list[dict[str, Any]]:
        with self._conn() as c:
            links = c.execute(
                "SELECT loop_id, reason FROM candidate_loops WHERE session_id=? AND candidate_id=?",
                (session_id, candidate_id),
            ).fetchall()
        out = []
        for l in links:
            st = self.loops._get_row(session_id, l["loop_id"])
            # Only treat as blocking if loop currently open/halted AND loop was opened for this candidate's current revision flow
            if st and st["status"] != "exited":
                out.append({"loop_id": l["loop_id"], "status": st["status"], "turns": st["turns"], "reason": l["reason"]})
        return out

    # ------------------------------------------------------------------
    # Shura critic workflow (blind external critic, H7, 35:8 safeguard)
    # ------------------------------------------------------------------
    def shura_brief(self, session_id: str, candidate_id: str) -> dict[str, Any]:
        self._get_session(session_id)
        cand = self._get_candidate(session_id, candidate_id)
        # Fetch exact Quran verses ONLY from provider for candidate's linked I1 inputs
        verses = []
        for iid in cand["input_ids"]:
            irec = self._get_input(session_id, iid)
            for vk in irec["verse_keys"]:
                vr = self.quran.get_verse(vk, offline=self.offline)
                verses.append({"verse_key": vk, "quran_arabic": vr["quran_arabic"], "translation_saheeh_en": (vr.get("translation") or {}).get("text")})

        # BLIND packet: deliberately strip author's bayan & ta_lif self-praise to prevent anchoring
        packet = {
            "goal_context": self._get_session(session_id)["goal"],
            "candidate_id": candidate_id,
            "candidate_kind": cand["kind"],
            "bare_claim": cand["claim"],
            "premises_for_review": (cand.get("verify") or {}).get("premises", []),
            "formal_check_summary": (cand.get("verify") or {}).get("track_a"),
            "verified_quran_ayat_cited_separate_from_commentary": verses,
            "blindness_note": "Author's persuasive bayan and self-justifications intentionally removed from this critic packet (anti-anchoring / anti-tazyin design).",
        }
        prompt = (
            "You are an independent adversarial critic (Shura / miḥakk reviewer) for a Mufakkira cognitive pipeline. "
            "You have NOT seen the author's chain of thought, and your job is to test, not flatter.\n"
            "Evaluate the bare claim and premises using four checks:\n"
            "F1 Wahy boundary: does any claim of revelation, legislation after Q 33:40, or non-ma'sum dream-as-law occur? Does it contradict explicit verified ayah text?\n"
            "Mantiq & premises: is the inference formally valid or merely plausible? Are premises proven ('ilm) or only conjectured (zann, Q 17:36)? Any equivocation or missing middle term?\n"
            "F2 Tazyin / rationalization: does the claim beautify ego, tribal loyalty, hawa or self-interest (Q 35:8, 15:39, 2:75)?\n"
            "F3-F4 Symbol & fruit: if symbolic/dream-based, is literal harm risk avoided (Q 37:107 principle)? Is fruit tazkiya/benefit or fujur/kibr/waswas (Q 91:8-9, 114:4-5)?\n"
            "Return STRICT JSON with keys: critic_id (string, your distinct name/id), verdict ('support'|'revise'|'reject'), "
            "blocking (boolean — true if author must NOT proceed without major rework), objections (list of strings with exact reasons and verse/logic locators).\n"
            "PACKET_JSON:\n" + json.dumps(packet, ensure_ascii=False, indent=2)
        )
        self._log(session_id, "S5-H7", "shura_brief_generated", {"candidate_id": candidate_id})
        return {
            "session_id": session_id, "candidate_id": candidate_id,
            "critic_prompt": prompt, "packet": packet,
            "usage": "Run this prompt in a FRESH subagent context or give to a qualified human (do not let the same author context self-grade). Then call 'shura-record' with the critic's JSON verdict.",
        }

    def shura_record(self, session_id: str, critic_id: str, verdict: str,
                     objections: list[str] | None = None, blocking: bool | None = None,
                     candidate_id: str | None = None) -> dict[str, Any]:
        s = self._get_session(session_id)
        verdict = str(verdict).strip().lower()
        if verdict not in SHURA_VERDICTS:
            raise ValueError(f"verdict must be one of {SHURA_VERDICTS}")
        objections = [str(o) for o in (objections or [])]
        blk = bool(blocking) if blocking is not None else (verdict in ("revise", "reject"))
        cid = str(critic_id).strip()
        if not cid:
            raise ValueError("critic_id must be non-empty")
        is_ext = cid.lower() != str(s["author_id"]).strip().lower()
        with self._conn() as c:
            cur = c.execute(
                "INSERT INTO shura_records (session_id, candidate_id, critic_id, verdict, objections_json, blocking, is_external, created_at) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (session_id, candidate_id, cid, verdict, json.dumps(objections, ensure_ascii=False), int(blk), int(is_ext), _now()),
            )
            rid = cur.lastrowid
        self._log(session_id, "H7", "shura_recorded", {"critic_id": cid, "verdict": verdict, "blocking": blk, "is_external": is_ext})

        # Record novelty for L7 if external (critic receipt is new external input!)
        l7 = None
        if is_ext:
            l7 = self.loops.record_event(session_id, "L7", f"External Shura critique from {cid}",
                                         evidence_items=[f"shura:{rid}:{cid}"], note=f"verdict={verdict}, blocking={blk}")
        return {
            "shura_id": rid, "critic_id": cid, "verdict": verdict, "blocking": blk,
            "objections": objections, "is_external": is_ext,
            "self_critique_notice": None if is_ext else "critic_id equals session author_id: recorded as self-muhasaba only — does NOT satisfy external Shura (F2 L7 / SHURA loop exit).",
            "L7_event": l7,
        }

    def _shura_state_for_candidate(self, session_id: str, candidate_id: str, author_id: str) -> tuple[bool, bool]:
        with self._conn() as c:
            rows = c.execute(
                "SELECT critic_id, verdict, blocking, is_external, created_at FROM shura_records "
                "WHERE session_id=? AND (candidate_id=? OR candidate_id IS NULL) ORDER BY id DESC",
                (session_id, candidate_id),
            ).fetchall()
        ext_rows = [dict(r) for r in rows if r["is_external"]]
        present = len(ext_rows) > 0
        # Clean if at least one external non-blocking support/revise receipt exists and NO later unaddressed blocking receipt
        clean = False
        if ext_rows:
            latest = ext_rows[0]
            # Also allow explicit support verdict after earlier revise/reject (latest governs)
            clean = (not bool(latest["blocking"])) and latest["verdict"] == "support"
            # Note: verdict 'revise' with blocking=False could allow after rework — be strict: require verdict=='support' or (verdict=='revise' and explicit resolved note? Keep 'support' clean).
        return present, clean

    # ------------------------------------------------------------------
    # S6: Furqan execution
    # ------------------------------------------------------------------
    def furqan(self, session_id: str, candidate_id: str,
               f1: dict | None = None, f2: dict | None = None,
               f3: dict | None = None, f4: dict | None = None,
               ta_bir_note: str | None = None) -> dict[str, Any]:
        s = self._require_g0(session_id)
        cand = self._get_candidate(session_id, candidate_id)
        if not cand.get("verify_status"):
            raise GateBlockedError("Run 'verify' before 'furqan' so premise grades and tracks are recorded.")

        ext_present, ext_clean = self._shura_state_for_candidate(session_id, candidate_id, s["author_id"])
        f3_eff = dict(f3 or {})
        if ta_bir_note and "ta_bir_note" not in f3_eff:
            f3_eff["ta_bir_note"] = ta_bir_note
        if not f3_eff.get("ta_bir_note") and cand["flags"].get("ta_bir_note"):
            f3_eff["ta_bir_note"] = cand["flags"]["ta_bir_note"]

        p_out = self.plugins.run_hook("furqan", {
            "session_id": session_id, "candidate_id": candidate_id,
            "claim": cand["claim"], "kind": cand["kind"],
            "candidate_flags": {k: v for k, v in cand["flags"].items() if k not in ("claims_new_wahy",)},
            "built_in_f1_input": f1,
        })
        res = run_furqan_gates(cand, f1, f2, f3_eff, f4, ext_clean, ext_present, plugin_furqan_out=p_out)

        # Monotonic re-assertion: never let plugin output alter F1 built-in hard block
        # (run_furqan_gates already treats plugin blocks as additive hard blocks and never removes built-in ones.)
        cand["furqan_status"] = res["overall"]
        cand["furqan"] = {**res, "external_shura_present": ext_present, "external_shura_clean": ext_clean, "plugin_raw": p_out}
        self._link_loops(session_id, candidate_id, res["open_loops"])
        self._save_candidate(cand)
        auto_closed = []
        if res["overall"] == "PASS":
            for lk in ("L7", "L8"):
                st = self.loops._get_row(session_id, lk)
                if st and st["status"] == "open" and self._loop_linked_to_candidate(session_id, candidate_id, lk):
                    er = self.loops.exit_loop(session_id, lk, "VERIFIED_CONVERGENCE",
                                              note="Furqan re-check passed all gates cleanly (F2/F3/F4 resolved).")
                    if er.get("ok"):
                        auto_closed.append(lk)

        quarantine_out = None
        if res["overall"] == "HARD_BLOCK":
            cand["disposition"] = Disposition.MARDUD.value
            cand["settled"] = True
            self._save_candidate(cand)
            quarantine_out = self._emit_output(session_id, candidate_id, "O5", Disposition.MARDUD.value, {
                "status": "QUARANTINED_MARDUD",
                "reason": "Blocked by Furqan firewall (F1 non-negotiable Wahy boundary / F4 harmful fruit / plugin safety block).",
                "claim_recorded_for_audit_only": cand["claim"],
                "furqan_reasons": [g for g in res["gates"].values() if g.get("status") in ("HARD_BLOCK", "FAIL_REJECT")],
                "cannot_be_externalized": True,
            })

        self._set_stage(session_id, "S6_FURQAN_PASS" if res["overall"] == "PASS" else ("S6_QUARANTINE_O5" if res["overall"] == "HARD_BLOCK" else "S6_RECOVERY_LOOPS"))
        self._log(session_id, "S6", "furqan", {"candidate_id": candidate_id, "overall": res["overall"]})

        return {
            "candidate_id": candidate_id, "furqan_overall": res["overall"],
            "gates": res["gates"], "open_loops": res["open_loops"],
            "recovery_actions": res["recovery_actions"],
            "quarantine_output": quarantine_out,
            "external_shura": {"present": ext_present, "clean": ext_clean},
            "auto_closed_gate_loops": auto_closed,
            "next_step": (
                "All F1-F4 gates passed. Run 'settle' to label disposition (Y1) and emit outputs O1-O6 (S7-S8)."
                if res["overall"] == "PASS" else
                "Candidate cannot proceed to positive S8 externalization. Resolve open loops / recovery actions or use 'settle' with request_tawaqquf=true (if not hard-blocked) to suspend safely."
            ),
        }

    # ------------------------------------------------------------------
    # S7-S8: Y1 confidence label, Y2 sukun, settle & terminal outputs O1-O6
    # ------------------------------------------------------------------
    def settle(self, session_id: str, candidate_id: str,
               request_tawaqquf: bool = False,
               test_plan: dict | None = None,
               khilafa_plan: dict | None = None,
               o6_reflection: str = "",
               author_reason: str = "") -> dict[str, Any]:
        s = self._get_session(session_id)
        cand = self._get_candidate(session_id, candidate_id)

        # Safe non-assertion exit: TAWAQQUF is ALWAYS available even if gates not passed
        if request_tawaqquf:
            t_item = self._add_tawaqquf(session_id, reason=author_reason or "Judgment suspended by agent via Tawaqquf discipline (Q 17:36)", candidate_id=candidate_id)
            cand["disposition"] = Disposition.TAWAQQUF.value
            cand["settled"] = True
            self._save_candidate(cand)
            self._log(session_id, "S7", "settle_tawaqquf", {"candidate_id": candidate_id})
            return {
                "candidate_id": candidate_id, "final_disposition": Disposition.TAWAQQUF.value,
                "label_arabic_concept": "Tawaqquf (توقف — hold judgment, D_M hold branch)",
                "sukun_y2_status": "Sukun deferred consciously — honest suspension rather than premature certainty (Q 17:36).",
                "outputs_emitted": [],
                "tawaqquf_register_entry": t_item,
                "action_boundary": "No public truth claim, doctrine or irreversible policy may be asserted on this suspended item until evidence loop L4 resolves.",
            }

        # Positive assertion outputs strictly require G0, verified Track pass, and F1-F4 PASS
        self._require_g0(session_id)
        if str(cand.get("verify_status") or "").startswith("FAIL"):
            raise GateBlockedError(
                f"Cannot settle positive outputs while verify_status is {cand.get('verify_status')!r} (rework required). "
                "Resolve the linked loop(s) and run 'verify' again, or pass request_tawaqquf=true to suspend judgment safely."
            )
        if cand["furqan_status"] != "PASS":
            if cand["furqan_status"] == "HARD_BLOCK":
                return {
                    "candidate_id": candidate_id, "final_disposition": Disposition.MARDUD.value,
                    "blocked": True, "reason": "Furqan HARD_BLOCK: positive output prohibited forever. Only O5 quarantine exists.",
                    "action": "Review audit report; create a new candidate addressing the boundary issue rather than attempting to repackage the same violation.",
                }
            raise GateBlockedError(
                f"Cannot settle positive outputs: furqan_status is {cand.get('furqan_status')!r} (must be 'PASS'). "
                "Run 'furqan' and complete recovery loops. Alternatively pass request_tawaqquf=true to suspend judgment (always permitted)."
            )

        unclosed = self._candidate_unclosed_loops(session_id, candidate_id)
        # Only block on L5/L6/L4/L2 epistemic rework loops linked to this candidate that remain unresolved;
        # F2/F3/F4 loops (L7/L8) are resolved via furqan PASS above (their linked loop may still say open unless exited -> require L7/L8 exit too for strict consistency!)
        if unclosed:
            raise GateBlockedError(
                f"Cannot settle while candidate-linked loops remain open/halted: {[u['loop_id'] + '(' + u['status'] + ')' for u in unclosed]}. "
                "Close loops properly with 'exit-loop' (SHURA lane requires recorded external critic receipt) or VERIFIED_CONVERGENCE after verified re-run."
            )

        # Extension settle hook (can only DOWNGRADE certainty)
        p_out = self.plugins.run_hook("settle", {
            "session_id": session_id, "candidate_id": candidate_id,
            "claim": cand["claim"], "kind": cand["kind"],
            "current_ceiling": cand["verify"]["disposition_ceiling"],
        })
        ceiling = cand["verify"]["disposition_ceiling"]
        plugin_max = p_out.get("max_disposition")
        plugin_downgraded = False
        if plugin_max:
            # Only allow plugin to push QATI down to ZANN, or any down to TAWAQQUF/MARDUD
            cur_val = ceiling
            if cur_val == "QATI" and plugin_max == "ZANN":
                ceiling = "ZANN"
                plugin_downgraded = True
            elif plugin_max in ("TAWAQQUF", "MARDUD") and cur_val not in ("MARDUD",):
                if plugin_max == "MARDUD" or GRADE_ORDER[cur_val] > GRADE_ORDER["TAWAQQUF"]:
                    ceiling = plugin_max
                    plugin_downgraded = True
            elif plugin_max == "ZANN" and cur_val == "TAKHYIL":
                ceiling = "ZANN"
                plugin_downgraded = True

        personal_inner = bool(cand["verify"].get("personal_inner_only")) or cand["verify_status"] == "PASS_PERSONAL_WITNESS"
        outputs: list[dict] = []

        # Determine Y1 label
        if ceiling == Disposition.QATI.value and not personal_inner:
            final_disp = Disposition.QATI.value
            y1_label = "D_Q: Qat'i / Yaqin (Burhani or direct Wahy-criterion)"
            proof_type = "burhani_formal_or_wahy_direct"
            if cand["verify"]["track_a"] and cand["verify"]["track_a"]["proof_form_valid"]:
                proof_type = "burhani_formal_deduction (machine-verified)"
            else:
                proof_type = "wahy_direct_text_restatement (verbatim criterion)"
            sukun_y2 = "Y2 Sukun al-Itminan — discursive ma'alaja al-fikr settles into witnessed yaqin (Q 2:260, Ibn Ashur); labeled with exact proof_type, not vague conviction."
            o1 = self._emit_output(session_id, candidate_id, "O1", final_disp, {
                "label": y1_label, "claim": cand["claim"], "proof_type": proof_type,
                "premises": cand["verify"]["premises"], "bayan": cand["bayan"],
                "scope_limits": cand["verify"]["premise_meta"]["grade_caps_applied"],
                "ikhtilaf_checked": True,
            })
            outputs.append(o1)
            # Store formal claims for future R5 ikhtilaf checks
            if cand["verify"].get("premises_formal_list"):
                pass

        elif personal_inner and ceiling == Disposition.QATI.value:
            # Personal witnessed yaqin: non-legislative, non-transferable proof for others (Ibn Ashur 2:260, 42:51)
            final_disp = Disposition.QATI.value
            y1_label = "Personal witnessed yaqin (mushahada — personal scope only, non-legislative)"
            sukun_y2 = "Personal sukun recorded as inner witness (Q 2:260) — explicitly NOT binding proof for others and never new legislation (Q 42:51, 33:40)."
            pers = self._emit_output(session_id, candidate_id, "O6", final_disp, {
                "label": y1_label, "claim": cand["claim"],
                "personal_only": True, "not_proof_for_others": True, "non_legislative": True,
                "non_propositional_core": True,
                "reflection": o6_reflection or cand["bayan"],
                "boundary": "Personal yaqin != public burhani O1 proof and != legislation (Ibn Ashur on 42:51 & 2:260).",
            })
            outputs.append(pers)
            # If khilafa_plan requested on personal yaqin -> refuse O4
            khilafa_plan = None

        elif ceiling == Disposition.ZANN.value:
            final_disp = Disposition.ZANN.value
            y1_label = "D_Z: Zann (probable working model — Q 17:36)"
            sukun_y2 = "Y2 status: working equanimity WITHOUT claiming Qat'i certainty — model remains open to disconfirmation."
            tp = test_plan or {}
            o2_payload = {
                "label": y1_label, "hypothesis": cand["claim"], "bayan": cand["bayan"],
                "proof_type": (cand["verify"]["track_a"] or {}).get("reason") or cand["verify_status"],
                "open_to_test": True, "teach_as_settled_dogma": False,
                "L9_mandatory_test_plan": {
                    "smallest_safe_test": tp.get("smallest_safe_test") or "Define a minimal, reversible empirical test before wide reliance (complete this field).",
                    "disconfirming_evidence": tp.get("disconfirming_evidence") or "State observations that would prove this Zann wrong (falsification condition).",
                    "success_criteria": tp.get("success_criteria") or "Define measurable outcome metric before running test.",
                    "loop": "L9 Empirical Consequence Loop — results return to S1A as fresh I2 data; honest update required (17:36).",
                },
                "plugin_downgraded_from_qati": plugin_downgraded,
            }
            outputs.append(self._emit_output(session_id, candidate_id, "O2", final_disp, o2_payload))

            # ZANN -> O4 Khilafa order ONLY as bounded pilot (never unbounded legislation from zann)
            if khilafa_plan:
                pilot_only = True
                outputs.append(self._emit_output(session_id, candidate_id, "O4", final_disp, {
                    "label": "O4 as bounded pilot institution/policy (pilot_only=True because Zann cannot ground unbounded irreversible legislation)",
                    "pilot_only": True, "initiative_13_11": khilafa_plan.get("initiative") or "Take small initiative under Q 13:11 within pilot scope.",
                    "scope_and_sunset": khilafa_plan.get("scope_and_sunset") or "Mandatory scope limit and review/sunset date attached.",
                    "harm_mitigation_2_30": khilafa_plan.get("harm_mitigation") or "Protect against fasad (2:30) via bounded trial and feedback L9.",
                }))

        elif ceiling == Disposition.TAKHYIL.value:
            final_disp = Disposition.TAKHYIL.value
            y1_label = "D_T: Takhyil / 'Ibra (valid as parable, symbol, poetic image or craft — non-literal)"
            sukun_y2 = "Y2 status: aesthetic/symbolic resonance acknowledged without conflating imagery with literal physical propositions (32:17, 12:111)."
            o3_payload = {
                "label": y1_label, "artifact_or_symbol": cand["claim"],
                "mathal": cand["mathal"], "mathal_limits_13_17_foam_boundary": cand["mathal_limits"] or cand["verify"]["track_b"]["steps"]["D2_design_gate_taswiya_taqdir_hidaya"].get("boundary_note"),
                "ta_lif_novel_composition": cand["ta_lif"], "tafsil_structure": cand["tafsil"],
                "bayan_expression_55_4": cand["bayan"],
                "non_literal_notice": "Valid as mathal/takhyil/'ibra (Q 12:111, 29:43; Ibn Rushd poetic premises) — do NOT cite as literal physics or legal text.",
            }
            outputs.append(self._emit_output(session_id, candidate_id, "O3", final_disp, o3_payload))
            if khilafa_plan:
                outputs.append(self._emit_output(session_id, candidate_id, "O4", final_disp, {
                    "label": "Cultural / moral practice inspired by craft (bounded by explicit non-literal notice)",
                    "initiative_13_11": khilafa_plan.get("initiative") or "Embody the parable's ethical lesson in concrete practice.",
                    "non_literal_notice": o3_payload["non_literal_notice"],
                }))

        elif ceiling == Disposition.TAWAQQUF.value:
            # Plugin hook forced Tawaqquf restriction
            t_item = self._add_tawaqquf(session_id, reason="Restricted to TAWAQQUF by monotonic plugin hook: " + str(p_out.get("warnings", [])), candidate_id=candidate_id)
            final_disp = Disposition.TAWAQQUF.value
            y1_label = "D_M (Tawaqquf branch) — plugin-restricted suspension"
            sukun_y2 = "Suspended by safety hook."
            return {
                "candidate_id": candidate_id, "final_disposition": final_disp,
                "tawaqquf_register_entry": t_item, "plugin_restricted": True,
                "outputs_emitted": [],
            }

        else:  # MARDUD via plugin restriction
            final_disp = Disposition.MARDUD.value
            y1_label = "D_M (Mardud branch) — plugin-restricted rejection"
            o5 = self._emit_output(session_id, candidate_id, "O5", final_disp, {
                "label": y1_label, "claim": cand["claim"], "plugin_restricted": True,
                "plugin_output": p_out, "cannot_be_externalized_as_fact": True,
            })
            outputs.append(o5)
            sukun_y2 = "Quarantined by safety restriction."

        # Optional O6 inner transformation companion when o6_reflection explicitly provided on non-personal paths
        if o6_reflection and not any(o["otype"] == "O6" for o in outputs):
            outputs.append(self._emit_output(session_id, candidate_id, "O6", final_disp, {
                "label": "O6 Inner transformation / dhawq note (non-propositional, personal)",
                "reflection": o6_reflection, "non_propositional": True,
                "not_proof_for_others": True,
            }))

        cand["disposition"] = final_disp
        cand["settled"] = True
        self._save_candidate(cand)
        self._set_stage(session_id, "S7_S8_SETTLED")

        # Store O1 formal claims for future macro-ikhtilaf checks: attach formal list to verify
        self._log(session_id, "S8", "settle", {"candidate_id": candidate_id, "disposition": final_disp, "outputs": [o["otype"] for o in outputs]})

        return {
            "candidate_id": candidate_id, "Y1_confidence_label": y1_label,
            "final_disposition": final_disp, "Y2_sukun_status": sukun_y2,
            "outputs_emitted": outputs,
            "plugin_settle_info": {"downgraded": plugin_downgraded, "warnings": p_out.get("warnings", [])},
            "outer_loop_next_steps": {
                "L9": "If O2/O3/O4 enters real world: audit outcomes and feed back to S1A (L9 controller).",
                "L10A": "If practice/result increases dhikr/shukr and benefit: log 'practice' to strengthen L10A upward spiral.",
                "L11": "If producing heritage for others: document sources and scope so next generation can do guided ijtihad, not blind taqlid (L11).",
            },
            "sources": "Q 2:30, 2:260, 12:111, 13:11, 13:17, 17:36, 29:43, 91:9; Ibn Ashur, Fakhr al-Razi, Ghazali, Iqbal",
        }

    def _known_o1_formal_claims(self, session_id: str) -> list[str]:
        with self._conn() as c:
            rows = c.execute("SELECT candidate_id FROM candidates WHERE session_id=? AND disposition='QATI' AND settled=1", (session_id,)).fetchall()
        claims = []
        for r in rows:
            cand = self._get_candidate(session_id, r["candidate_id"])
            v = cand.get("verify") or {}
            cf = v.get("claim_formal_stored")
            if cf:
                claims.append(cf)
        return claims

    def _emit_output(self, session_id: str, candidate_id: str | None, otype: str,
                     disposition: str, payload: dict) -> dict[str, Any]:
        with self._conn() as c:
            cnt = c.execute("SELECT COUNT(*) FROM outputs WHERE session_id=? AND otype=?", (session_id, otype)).fetchone()[0]
            oid = f"{otype}-{cnt + 1}"
            c.execute(
                "INSERT INTO outputs VALUES (?,?,?,?,?,?,?)",
                (oid, session_id, candidate_id, otype, disposition,
                 json.dumps(payload, ensure_ascii=False), _now()),
            )
        return {"output_id": oid, "otype": otype, "disposition": disposition, **payload}

    # ------------------------------------------------------------------
    # Report & Mermaid trace materialization
    # ------------------------------------------------------------------
    def build_report(self, session_id: str, fetch_tafsir: bool = False,
                     tafsir_id: int = 169, offline: bool = False) -> dict[str, Any]:
        s = self._get_session(session_id)
        offline_eff = offline or self.offline
        with self._conn() as c:
            inputs = c.execute("SELECT * FROM inputs WHERE session_id=? ORDER BY created_at", (session_id,)).fetchall()
            cands = c.execute("SELECT * FROM candidates WHERE session_id=? ORDER BY created_at", (session_id,)).fetchall()
            outputs = c.execute("SELECT * FROM outputs WHERE session_id=? ORDER BY created_at", (session_id,)).fetchall()
            taqq = c.execute("SELECT * FROM tawaqquf_register WHERE session_id=?", (session_id,)).fetchall()
            events = c.execute("SELECT seq, stage, action, detail_json, ts FROM event_log WHERE session_id=? ORDER BY seq", (session_id,)).fetchall()
            shuras = c.execute("SELECT * FROM shura_records WHERE session_id=?", (session_id,)).fetchall()

        # Materialize ALL Quran Arabic ONLY from QuranProvider right now
        quran_map: dict[str, dict] = {}
        input_out = []
        for r in inputs:
            d = dict(r)
            d["verified"] = bool(d["verified"])
            vks = json.loads(d["verse_keys"] or "[]")
            d["verse_keys"] = vks
            d["meta"] = json.loads(d["meta_json"] or "{}")
            d.pop("meta_json", None)
            for vk in vks:
                if vk not in quran_map:
                    quran_map[vk] = self.quran.get_verse(vk, offline=offline_eff)
            input_out.append(d)

        tafsir_blocks = []
        if fetch_tafsir:
            for vk in sorted(quran_map.keys())[:8]:
                try:
                    tafsir_blocks.append(self.tafsir.get_tafsir(vk, tafsir_id=tafsir_id, offline=offline_eff))
                except Exception as e:
                    tafsir_blocks.append({"verse_key": vk, "error": str(e), "tafsir_status": "unavailable-retrieval-reported-not-fabricated"})

        cand_out = []
        for r in cands:
            d = dict(r)
            d["terms"] = json.loads(d.pop("terms_json") or "{}")
            d["input_ids"] = json.loads(d.pop("input_ids") or "[]")
            d["flags"] = json.loads(d.pop("flags_json") or "{}")
            vj = d.pop("verify_json", None)
            d["verify"] = json.loads(vj) if vj else None
            fj = d.pop("furqan_json", None)
            d["furqan"] = json.loads(fj) if fj else None
            cand_out.append(d)

        out_buckets = {f"O{i}": [] for i in range(1, 7)}
        out_list = []
        for r in outputs:
            d = dict(r)
            pl = json.loads(d.pop("payload_json"))
            rec = {**d, **pl}
            out_list.append(rec)
            if d["otype"] in out_buckets:
                out_buckets[d["otype"]].append(rec)

        hab = self.loops._get_hab(session_id)
        report = {
            "session": {k: v for k, v in s.items()},
            "quran_arabic_corpus_materialized_from_provider_only": quran_map,
            "inputs": input_out,
            "candidates": cand_out,
            "outputs_by_terminal_type": {
                "O1_Verified_Ilm": out_buckets["O1"],
                "O2_Provisional_Zann_Hypotheses": out_buckets["O2"],
                "O3_Creative_San_a_Takhyil": out_buckets["O3"],
                "O4_Ethical_Civilizational_Order": out_buckets["O4"],
                "O5_Mardud_Quarantine": out_buckets["O5"],
                "O6_Inner_Transformation_Non_Propositional": out_buckets["O6"],
            },
            "w1_tawaqquf_suspended_items": [dict(t) for t in taqq],
            "tafsir_retrieved_attributed": tafsir_blocks,
            "loops_state": self.loops.session_loops(session_id),
            "habituation_self_audit": self.loops.habituation_summary(hab),
            "habituation_disclaimer": HABIT_DISCLAIMER,
            "shura_records": [
                {k: v for k, v in {**dict(x), "objections": json.loads(x["objections"])}.items() if k != "objections_json"}
                for x in shuras
            ],
            "audit_trail": [
                {"seq": e[0], "stage": e[1], "action": e[2], "detail": json.loads(e[3]), "ts": e[4]} for e in events
            ],
            "epistemic_layer_notice": (
                "Layers kept separate: (1) Quran Uthmani Arabic in `quran_arabic_corpus_materialized_from_provider_only` "
                "(exact Quran.com text); (2) Tafsir (named author commentary in `tafsir_retrieved_attributed`, never Quran wording); "
                "(3) Philosophy lenses (attributed in node/loop sources); (4) Engineered synthesis & labels (Mufakkira workflow constructs). "
                "Replies to end users MUST keep these four layers visually and textually separate."
            ),
        }
        return report

    def report_mermaid(self, session_id: str) -> str:
        """Generate a valid Mermaid flowchart LR of the actual executed session trace."""
        with self._conn() as c:
            events = c.execute(
                "SELECT seq, stage, action, detail_json FROM event_log WHERE session_id=? ORDER BY seq",
                (session_id,),
            ).fetchall()
            cands = {r[0]: dict(r) for r in c.execute("SELECT * FROM candidates WHERE session_id=?", (session_id,)).fetchall()}

        lines = ["flowchart LR"]
        lines.append("    classDef proc fill:#FDFBF7,stroke:#2E4963,stroke-width:1.5px,color:#1F2421;")
        lines.append("    classDef gate fill:#EEF3F8,stroke:#2E4963,stroke-width:2px,color:#1F2421;")
        lines.append("    classDef good fill:#EAF2EC,stroke:#355F4B,stroke-width:2px,color:#1F2421;")
        lines.append("    classDef bad fill:#FAEAE5,stroke:#B5412B,stroke-width:2px,color:#1F2421;")
        lines.append("    classDef cre fill:#FBF4E2,stroke:#9C6E1E,stroke-width:1.8px,color:#1F2421;")

        def clean(s: str, n: int = 46) -> str:
            t = str(s).replace('"', "'").replace("\n", " ").replace("[", "(").replace("]", ")").strip()
            return t[:n]

        prev_nid = None
        nodes: list[tuple[str, str, str]] = []
        edges: list[str] = []
        loop_edges: list[tuple[str, str, str]] = []

        for seq, stage, action, detail_json in events:
            detail = json.loads(detail_json)
            nid = f"E{seq}"
            label = f"{stage}: {action}"
            if "candidate_id" in detail:
                cid = str(detail["candidate_id"])
                label = f"{cid} ({action[:22]})"
            nodes.append((nid, label, "proc"))
            if prev_nid:
                edges.append(f"    {prev_nid} --> {nid}")
            prev_nid = nid

            # Attach loop summary node for failures
            for lk in ("L0_loop", "L2_creative_loop"):
                if lk in detail and isinstance(detail[lk], dict):
                    pass

        # Candidate terminal nodes
        for cid, cd in sorted(cands.items()):
            t_nid = f"T_{cid.replace('-', '_')}"
            disp = cd.get("disposition") or cd.get("furqan_status") or "UNSETTLED"
            cls = "good" if disp == "QATI" else ("bad" if disp == "MARDUD" else "cre")
            nodes.append((t_nid, f"{cid}: {disp}", cls))
            if prev_nid:
                edges.append(f"    {prev_nid} --> {t_nid}")
                prev_nid = t_nid

        # Active/open/halted loops shown as dashed feedback controllers
        loop_targets = {
            "L0": "S0", "L1": "S1A", "L2": "M1", "L3": "M1", "L4": "S1A",
            "L5": "M2", "L6": "M1", "L7": "H7", "L8": "V2", "L9": "S1A",
            "L10A": "G0", "L10B": "S0", "L11": "INH", "L11A": "CSED", "L12": "R1",
        }
        loop_states = self.loops.session_loops(session_id)
        # Anchor loop edges to session start or appropriate existing stage node
        stage_anchor: dict[str, str] = {}
        for nid, label, _ in nodes:
            st = label.split(":")[0]
            if st.startswith("S"):
                stage_anchor.setdefault(st, nid)
            if "T0" in label or "t0" in label:
                stage_anchor.setdefault("T0", nid)

        for ls in loop_states:
            lid = ls["loop_id"]
            l_nid = f"LOOP_{lid}"
            st_label = f"{lid} [{ls['status']}]"
            cls = "bad" if ls["status"] == "halted" else ("good" if ls["status"] == "exited" else "gate")
            nodes.append((l_nid, st_label, cls))
            # Connect from session first node and to a loop return anchor label
            if nodes:
                edges.append(f"    {nodes[0][0]} -.->|\"tracks\"| {l_nid}")

        for nid, label, cls in nodes:
            lines.append(f'    {nid}["{clean(label, 56)}"]:::{cls}')
        lines.extend(edges)
        return "\n".join(lines) + "\n"

    def markdown_summary(self, session_id: str) -> str:
        rep = self.build_report(session_id, fetch_tafsir=False)
        out = [f"# Mufakkira Session Audit — `{session_id}`", ""]
        s = rep["session"]
        out.append(f"- **Goal:** {s['goal']}")
        out.append(f"- **Intention:** {s['intention']}")
        out.append(f"- **G0 passed:** {s['g0_passed']} | **Stage:** {s['stage']}")
        out.append(f"- **Habituation proxy (self-audit only):** {rep['habituation_self_audit']['active_loop']} — *{rep['habituation_disclaimer']}*")
        out.append("")
        if rep["quran_arabic_corpus_materialized_from_provider_only"]:
            out.append("## Verified Qur'an Arabic (exact Uthmani — Quran.com provider, kept separate from all commentary)")
            out.append("")
            for vk, v in rep["quran_arabic_corpus_materialized_from_provider_only"].items():
                out.append(f"### Q {vk} ({v['surah_name']})")
                out.append(f"**Arabic (Uthmani):** {v['quran_arabic']}")
                tr = (v.get("translation") or {}).get("text")
                if tr:
                    out.append(f"**English translation ({(v.get('translation') or {}).get('name')} — translation, not Arabic text):** {tr}")
                out.append(f"*Locator:* {v['locator_url']} | *Arabic source:* {v['arabic_source']}")
                out.append("")
        if rep["candidates"]:
            out.append("## Candidates, Gates & Epistemic Dispositions")
            out.append("")
            for c in rep["candidates"]:
                out.append(f"- **`{c['candidate_id']}` ({c['kind']}):** {c['claim']}")
                out.append(f"  - Verify: `{c.get('verify_status')}` | Furqan: `{c.get('furqan_status')}` | Final disposition: **`{c.get('disposition') or 'unsettled'}`**")
        out.append("")
        if rep["w1_tawaqquf_suspended_items"]:
            out.append("## W1 Tawaqquf — Suspended Judgments (held open, NOT facts and NOT rejected)")
            out.append("")
            for t in rep["w1_tawaqquf_suspended_items"]:
                out.append(f"- {t['reason']}")
        o5s = rep["outputs_by_terminal_type"]["O5_Mardud_Quarantine"]
        if o5s:
            out.append("\n## O5 Mardud — Rejected / Quarantined (barred from externalization)\n")
            for o in o5s:
                out.append(f"- `{o['output_id']}`: {o.get('reason') or o.get('label')}")
        out.append("\n## Loops State\n")
        for ls in rep["loops_state"]:
            out.append(f"- `{ls['loop_id']}` — {ls['name']}: status=**{ls['status']}**, turns={ls['turns']}, no-novelty streak={ls['no_novelty_streak']}")
        return "\n".join(out) + "\n"
