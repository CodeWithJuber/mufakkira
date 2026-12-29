"""Loop & Spiral Controllers — L0 through L12 (including L10A, L10B, L11A sub-loop).

Deterministic loop governance (anti-waswas / anti-rumination engineering):
  - Novelty is NOT accepted on the caller's word. A turn counts as novel ONLY when it
    carries a new evidence/source fingerprint (evidence_items) or a new structural_change
    key not seen earlier in the loop (immediate repeat OR A->B->A oscillation both rejected).
  - 3 consecutive turns without new evidence/structure -> HALT_ENFORCED (Q 114:4-5 vs 3:191;
    Poster 3 HALT rule). A halted loop refuses further turns until exited through one of
    the canonical exit lanes and reopened with genuinely new external input (max 2 reopens).
  - External SHURA exit rejects critic_id == session author_id (35:8 self-advice trap).
  - Moral habituation (L10B downward spiral) cannot jump straight into L10A: it must pass
    through the ESC bridge (Tawba/Dhikr + corrective deed OR external Shura) — Poster 4A ESC.
  - Spiritual-hygiene state is explicitly labeled a behavioral self-audit proxy, NEVER a
    measurement of a person's soul, nafs rank, or divine judgment.
"""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
from datetime import datetime, timezone
from typing import Any, Callable

from .models import EXIT_LANES

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

NO_NOVELTY_HALT = 3
MAX_REOPENS = 2

# Per-loop hard turn ceilings (open-ended L9 only halts on no-novelty streak, not on turns with fresh data)
TURN_CEILINGS = {"L0": 5, "L9": None}
DEFAULT_TURN_CEILING = 16

UP_PRACTICES = {"dhikr_shukr", "corrective_deed", "sought_shura", "advice_accepted", "mujahada_truth", "tawba_sincere"}
DOWN_PRACTICES = {"ignored_truth", "rationalized_sin", "advice_rejected", "taqlid_without_audit", "kibr_refusal"}

HABIT_DISCLAIMER = (
    "Behavioral self-audit proxy for habit direction only — NOT a measurement of a human soul, "
    "a nafs rank, divine favor, or another person's spiritual state."
)


def _fingerprint(evidence_items: list[str], structural_key: str = "") -> tuple[str, bool]:
    ev = sorted({str(x).strip().lower() for x in (evidence_items or []) if str(x).strip()})
    sk = str(structural_key or "").strip().lower()
    has_basis = bool(ev) or bool(sk)
    canon = json.dumps({"ev": ev, "sk": sk}, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(canon.encode("utf-8")).hexdigest(), has_basis


class LoopController:
    def __init__(self, db_path: str, spec_path: str | None = None) -> None:
        self.db_path = db_path
        spec_path = spec_path or os.path.join(DATA_DIR, "loops_spec.json")
        with open(spec_path, encoding="utf-8") as f:
            raw = json.load(f)["loops"]
        self.specs: dict[str, dict[str, Any]] = {l["id"]: l for l in raw}
        # Explicit sub-loop L11A documented in L11 name & Poster 4C
        l11 = self.specs.get("L11", {})
        self.specs["L11A"] = {
            "id": "L11A",
            "name": "Taqlid Stagnation Sub-loop (of L11)",
            "class": l11.get("class", "Generational stagnation sub-loop"),
            "trigger": "Inheritance Path A (unexamined taqlid) repeats across generations without root audit.",
            "path": "INH Path A (Taqlid) -> CSED unchanged -> INH Path A (L11A)",
            "exit_condition": "Exit L11A into Path C (Guided Ijtihad) with root citations + context data + scholarly review, or face crisis rupture (Path B).",
            "sources": "Q 2:170-171; Iqbal (guided but unhampered ijtihad); Ibn Ashur (khilafa as teaching progeny + sann al-nizam).",
            "sub_loop_of": "L11",
        }
        with sqlite3.connect(self.db_path) as c:
            c.execute(
                """CREATE TABLE IF NOT EXISTS loop_states (
                    session_id TEXT NOT NULL,
                    loop_id TEXT NOT NULL,
                    turns INTEGER NOT NULL DEFAULT 0,
                    no_novelty_streak INTEGER NOT NULL DEFAULT 0,
                    status TEXT NOT NULL DEFAULT 'open',
                    last_fingerprint TEXT,
                    seen_fingerprints TEXT NOT NULL DEFAULT '[]',
                    history TEXT NOT NULL DEFAULT '[]',
                    reopen_count INTEGER NOT NULL DEFAULT 0,
                    exit_lane TEXT,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY (session_id, loop_id)
                )"""
            )
            c.execute(
                """CREATE TABLE IF NOT EXISTS habituation_state (
                    session_id TEXT PRIMARY KEY,
                    momentum TEXT NOT NULL DEFAULT 'STEADY',
                    streak_len INTEGER NOT NULL DEFAULT 0,
                    esc_completed INTEGER NOT NULL DEFAULT 0,
                    log TEXT NOT NULL DEFAULT '[]',
                    updated_at TEXT NOT NULL
                )"""
            )

    def _conn(self) -> sqlite3.Connection:
        c = sqlite3.connect(self.db_path, timeout=30)
        c.row_factory = sqlite3.Row
        return c

    def _get_row(self, session_id: str, loop_id: str) -> dict[str, Any] | None:
        with self._conn() as c:
            r = c.execute(
                "SELECT * FROM loop_states WHERE session_id=? AND loop_id=?",
                (session_id, loop_id),
            ).fetchone()
            return dict(r) if r else None

    def _save_row(self, row: dict[str, Any]) -> None:
        with self._conn() as c:
            c.execute(
                """INSERT OR REPLACE INTO loop_states
                   (session_id, loop_id, turns, no_novelty_streak, status, last_fingerprint,
                    seen_fingerprints, history, reopen_count, exit_lane, updated_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    row["session_id"], row["loop_id"], row["turns"], row["no_novelty_streak"],
                    row["status"], row["last_fingerprint"], row["seen_fingerprints"],
                    row["history"], row["reopen_count"], row.get("exit_lane"),
                    datetime.now(timezone.utc).isoformat(),
                ),
            )

    def public_state(self, row: dict[str, Any]) -> dict[str, Any]:
        return {
            "loop_id": row["loop_id"], "name": self.specs.get(row["loop_id"], {}).get("name", row["loop_id"]),
            "turns": row["turns"], "no_novelty_streak": row["no_novelty_streak"],
            "status": row["status"], "halted": row["status"] == "halted",
            "reopen_count": row["reopen_count"], "exit_lane": row.get("exit_lane"),
            "history_tail": json.loads(row["history"])[-5:],
        }

    def session_loops(self, session_id: str) -> list[dict[str, Any]]:
        with self._conn() as c:
            rows = c.execute(
                "SELECT * FROM loop_states WHERE session_id=? ORDER BY loop_id",
                (session_id,),
            ).fetchall()
        return [self.public_state(dict(r)) for r in rows]

    def record_event(self, session_id: str, loop_id: str, action: str,
                     evidence_items: list[str] | None = None,
                     structural_key: str = "", note: str = "",
                     novelty_claim: bool | None = None,
                     author_id: str = "default-author") -> dict[str, Any]:
        loop_id = loop_id.upper()
        if loop_id not in self.specs:
            raise ValueError(f"Unknown loop {loop_id!r}. Valid loops: {sorted(self.specs.keys())}")

        row = self._get_row(session_id, loop_id)
        now = datetime.now(timezone.utc).isoformat()
        if row and row["status"] == "halted":
            return {
                "accepted": False, "halted": True, "is_new_basis": False, "halt_code": "HALT_ENFORCED",
                "message": "Loop is already HALTED (anti-rumination rule). Further iteration without exit is blocked.",
                "state": self.public_state(row),
                "required_action": "Call 'exit-loop' with one of EXIT_LANES (SHURA requires external critic_id). To restart with genuinely new external evidence, call 'reopen-loop'.",
                "exit_lanes": list(EXIT_LANES),
                "recommended_exit": self._recommend_exit(loop_id),
            }
        if row and row["status"] == "exited":
            return {
                "accepted": False, "halted": False, "is_new_basis": False, "halt_code": "LOOP_ALREADY_EXITED",
                "message": f"Loop already exited via lane {row.get('exit_lane')}. Use 'reopen-loop' with genuinely new external input to start a fresh bounded cycle.",
                "state": self.public_state(row),
            }

        if row is None:
            row = {
                "session_id": session_id, "loop_id": loop_id, "turns": 0,
                "no_novelty_streak": 0, "status": "open", "last_fingerprint": None,
                "seen_fingerprints": "[]", "history": "[]", "reopen_count": 0,
                "exit_lane": None,
            }

        fp, has_basis = _fingerprint(evidence_items or [], structural_key)
        seen = json.loads(row["seen_fingerprints"])
        history = json.loads(row["history"])

        override_reason = None
        repeat_type = None
        if not has_basis:
            is_new = False
            if novelty_claim:
                override_reason = "novelty_claim_ignored_no_evidence_or_structure_basis"
        elif fp == row["last_fingerprint"]:
            is_new = False
            repeat_type = "immediate_repeat"
        elif fp in seen:
            is_new = False
            repeat_type = "oscillation_A_to_B_to_A_repeat"
        else:
            is_new = True

        row["turns"] += 1
        if is_new:
            row["no_novelty_streak"] = 0
        else:
            row["no_novelty_streak"] += 1
        row["last_fingerprint"] = fp
        seen.append(fp)
        row["seen_fingerprints"] = json.dumps(seen[-80:])

        ceiling = TURN_CEILINGS.get(loop_id, DEFAULT_TURN_CEILING)
        halt_reasons = []
        if row["no_novelty_streak"] >= NO_NOVELTY_HALT:
            halt_reasons.append(f"{NO_NOVELTY_HALT} consecutive turns without new evidence/structure (waswas anti-rumination halting rule)")
        if ceiling is not None and row["turns"] >= ceiling:
            halt_reasons.append(f"Hard loop turn ceiling reached ({ceiling} turns)")

        halted_now = bool(halt_reasons)
        if halted_now:
            row["status"] = "halted"

        ev = {
            "turn": row["turns"], "ts": now, "action": str(action)[:300],
            "is_new_basis": is_new, "repeat_type": repeat_type,
            "streak": row["no_novelty_streak"],
            "note": str(note)[:400],
            "novelty_claim_overridden": override_reason,
        }
        history.append(ev)
        row["history"] = json.dumps(history[-60:])
        self._save_row(row)

        spec = self.specs[loop_id]
        out = {
            "accepted": True, "is_new_basis": is_new, "repeat_type": repeat_type,
            "novelty_claim_overridden": override_reason,
            "halted": halted_now, "halt_code": "HALT_ENFORCED" if halted_now else None,
            "halt_reasons": halt_reasons,
            "state": self.public_state(row),
            "loop_exit_rule_reference": spec.get("exit_condition"),
            "sources": spec.get("sources"),
        }
        if halted_now:
            out["message"] = (
                "HALT enforced: Tafakkur has converged into non-converging repetition. "
                "Stop iterating on the same thoughts and exit through a real-world lane."
            )
            out["exit_lanes"] = list(EXIT_LANES)
            out["recommended_exit"] = self._recommend_exit(loop_id)
        elif not is_new:
            out["message"] = (
                f"Turn recorded as repetition ({repeat_type or 'no novelty basis'}). "
                f"No-novelty streak = {row['no_novelty_streak']}/{NO_NOVELTY_HALT}. "
                "Supply genuinely new evidence_items (new observation/source/experiment IDs) or a real structural_change to break the loop."
            )
        return out

    def _recommend_exit(self, loop_id: str) -> dict[str, Any]:
        table = {
            "L4": {"lane": "TAWAQQUF", "detail": "Hold judgment (W1, Q 17:36) and either run one bounded experiment (SMALL_AMAL) or ask a domain expert (SHURA)."},
            "L5": {"lane": "SHURA", "detail": "Have an external logician/critic formalize or critique the argument rather than polishing the same invalid form."},
            "L6": {"lane": "SHURA", "detail": "External system-level review (Shura) or Tawaqquf on the contested sub-claim until macro-ikhtilaf resolves."},
            "L7": {"lane": "SHURA", "detail": "Forced external Shura / honest critic (42:38) — tazyin (35:8) makes purely internal advice unreliable."},
            "L8": {"lane": "TAWAQQUF", "detail": "Do NOT act on the symbol literally; suspend interpretation or seek qualified ta'bir/arbitration guidance."},
            "L2": {"lane": "SMALL_AMAL", "detail": "Build the smallest physical/rough prototype instead of re-imagining the same composition."},
            "L3": {"lane": "SMALL_AMAL", "detail": "Test articulation on a real listener/reader outside your own head (Shura) rather than rewording alone."},
        }
        return table.get(loop_id, {"lane": "TAWAQQUF", "detail": "Pause loop; choose Tawaqquf, small bounded Amal, Dhikr/Tazkiya reset, or external Shura."})

    def exit_loop(self, session_id: str, loop_id: str, lane: str,
                  note: str = "", critic_id: str | None = None,
                  author_id: str = "default-author",
                  shura_validator: Callable[[str], bool] | None = None) -> dict[str, Any]:
        loop_id = loop_id.upper()
        lane = str(lane).strip().upper()
        allowed = list(EXIT_LANES) + ["VERIFIED_CONVERGENCE"]
        if lane not in allowed:
            raise ValueError(f"Invalid exit lane {lane!r}; choose from {allowed}")
        row = self._get_row(session_id, loop_id)
        if not row:
            raise ValueError(f"No active loop {loop_id} found for session {session_id}")
        if row["status"] == "exited":
            return {"ok": True, "already_exited": True, "state": self.public_state(row)}

        if lane == "VERIFIED_CONVERGENCE" and row["status"] == "halted":
            return {
                "ok": False, "error": "CONVERGENCE_AFTER_HALT_REJECTED",
                "message": "Loop halted for non-convergence cannot be closed by declaring 'converged'. Exit via TAWAQQUF, SMALL_AMAL, DHIKR_TAZKIYA or external SHURA.",
            }
        if lane == "SHURA":
            cid = str(critic_id or "").strip()
            if not cid or cid.lower() == str(author_id).strip().lower():
                return {
                    "ok": False, "error": "SELF_SHURA_REJECTED",
                    "message": "SHURA exit requires critic_id different from session author_id. Under tazyin (Q 35:8, Ibn Ashur) self-advice repeats the closed loop.",
                }
            if shura_validator is not None and not shura_validator(cid):
                return {
                    "ok": False, "error": "SHURA_RECEIPT_NOT_FOUND",
                    "message": f"No recorded Shura critique from critic_id={cid!r} found for this session. Run 'shura' / record critique first so the exit is grounded in an actual critique receipt, not an asserted name.",
                }

        row["status"] = "exited"
        row["exit_lane"] = lane
        hist = json.loads(row["history"])
        hist.append({"event": "EXIT", "lane": lane, "note": note, "critic_id": critic_id,
                     "ts": datetime.now(timezone.utc).isoformat()})
        row["history"] = json.dumps(hist[-60:])
        self._save_row(row)
        return {"ok": True, "exited_via": lane, "state": self.public_state(row)}

    def reopen_from_exit(self, session_id: str, loop_id: str,
                         external_input_items: list[str], note: str = "") -> dict[str, Any]:
        loop_id = loop_id.upper()
        row = self._get_row(session_id, loop_id)
        if not row:
            raise ValueError(f"No loop {loop_id} found for session {session_id}")
        if row["status"] == "open":
            return {"ok": False, "error": "LOOP_ALREADY_OPEN", "state": self.public_state(row)}
        if row["reopen_count"] >= MAX_REOPENS:
            return {
                "ok": False, "error": "REOPEN_CIRCUIT_BREAKER_TRIPPED",
                "message": f"Loop already reopened {row['reopen_count']} times. Circuit breaker engaged: escalate to a human decision-maker or take real-world action (SMALL_AMAL); stop reopening the same cognitive loop.",
            }
        if not external_input_items or not any(str(x).strip() for x in external_input_items):
            return {
                "ok": False, "error": "EXTERNAL_INPUT_REQUIRED",
                "message": "Reopening requires genuinely new external_input_items (new observation/source/experiment/critique IDs).",
            }
        fp, _ = _fingerprint(external_input_items, "")
        seen = json.loads(row["seen_fingerprints"])
        if fp in seen:
            return {
                "ok": False, "error": "STALE_REOPEN_INPUT",
                "message": "This exact external_input_items set was already used in an earlier cycle. Provide genuinely new external material.",
            }
        row["status"] = "open"
        row["turns"] = 0
        row["no_novelty_streak"] = 0
        row["reopen_count"] += 1
        row["exit_lane"] = None
        row["last_fingerprint"] = fp
        row["seen_fingerprints"] = json.dumps(seen + [fp])
        hist = json.loads(row["history"])
        hist.append({"event": "REOPEN_WITH_NEW_EXTERNAL_INPUT", "items_count": len(external_input_items),
                     "note": note, "ts": datetime.now(timezone.utc).isoformat()})
        row["history"] = json.dumps(hist[-60:])
        self._save_row(row)
        return {"ok": True, "reopen_count": row["reopen_count"], "state": self.public_state(row)}

    # ------------------------------------------------------------------
    # Moral habituation & ESC bridge (L10A / L10B / ESC on Poster 4A)
    # ------------------------------------------------------------------

    def _get_hab(self, session_id: str) -> dict[str, Any]:
        with self._conn() as c:
            r = c.execute("SELECT * FROM habituation_state WHERE session_id=?", (session_id,)).fetchone()
        if r:
            return dict(r)
        return {
            "session_id": session_id, "momentum": "STEADY", "streak_len": 0,
            "esc_completed": 1, "log": "[]", "updated_at": "",
        }

    def _save_hab(self, h: dict[str, Any]) -> None:
        with self._conn() as c:
            c.execute(
                "INSERT OR REPLACE INTO habituation_state VALUES (?,?,?,?,?,?)",
                (h["session_id"], h["momentum"], h["streak_len"], h["esc_completed"], h["log"],
                 datetime.now(timezone.utc).isoformat()),
            )

    def record_practice(self, session_id: str, kind: str, note: str = "") -> dict[str, Any]:
        kind = str(kind).strip().lower()
        if kind not in UP_PRACTICES and kind not in DOWN_PRACTICES:
            raise ValueError(f"Practice kind must be one of {sorted(UP_PRACTICES | DOWN_PRACTICES)}")
        h = self._get_hab(session_id)
        log = json.loads(h["log"])
        direction = "UP" if kind in UP_PRACTICES else "DOWN"

        if direction == "DOWN":
            h["momentum"] = "DOWN"
            h["esc_completed"] = 0  # new downward spell needs fresh ESC bridge
            h["streak_len"] = (h["streak_len"] + 1) if h["streak_len"] > 0 and log and log[-1]["direction"] == "DOWN" else 1
        else:
            if h["momentum"] == "DOWN" and not h["esc_completed"]:
                # Cannot skip ESC bridge
                log.append({"practice": kind, "blocked_without_esc": True, "ts": datetime.now(timezone.utc).isoformat()})
                h["log"] = json.dumps(log[-40:])
                self._save_hab(h)
                return {
                    "accepted": False, "esc_required": True,
                    "message": "Current habituation trajectory is DOWN (L10B). Positive practices cannot be logged as an upward spiral jump until the ESC bridge is completed.",
                    "next_step": "Call 'esc' with tawba_dhikr_note AND (corrective_deed_note OR external shura_critic_id) — Poster 4A ESC escape hatch.",
                    "habituation": self.habituation_summary(h),
                    "disclaimer": HABIT_DISCLAIMER,
                }
            h["momentum"] = "UP"
            h["streak_len"] = (h["streak_len"] + 1) if log and log[-1].get("direction") == "UP" else 1

        log.append({"practice": kind, "direction": direction, "note": str(note)[:200],
                    "ts": datetime.now(timezone.utc).isoformat()})
        h["log"] = json.dumps(log[-40:])
        self._save_hab(h)
        return {
            "accepted": True, "habituation": self.habituation_summary(h),
            "loop_ref": "L10A" if direction == "UP" else "L10B",
            "sources": self.specs["L10A"]["sources"] if direction == "UP" else self.specs["L10B"]["sources"],
            "disclaimer": HABIT_DISCLAIMER,
        }

    def complete_esc(self, session_id: str, tawba_dhikr_note: str,
                     corrective_deed_note: str = "", shura_critic_id: str | None = None,
                     author_id: str = "default-author") -> dict[str, Any]:
        h = self._get_hab(session_id)
        cid = str(shura_critic_id or "").strip()
        external_shura_ok = bool(cid) and cid.lower() != str(author_id).strip().lower()
        if not str(tawba_dhikr_note or "").strip():
            return {"ok": False, "error": "ESC requires non-empty tawba_dhikr_note (repentance/remembrance action taken, not mere intention label)"}
        if not str(corrective_deed_note or "").strip() and not external_shura_ok:
            return {
                "ok": False, "error": "ESC requires either corrective_deed_note OR an external shura_critic_id distinct from author_id (39:53 + 42:38 integration).",
            }
        was_down = h["momentum"] == "DOWN"
        h["esc_completed"] = 1
        if was_down:
            h["momentum"] = "STEADY_READY_FOR_L10A"
        h["streak_len"] = 0
        log = json.loads(h["log"])
        log.append({"event": "ESC_BRIDGE", "was_down": was_down, "has_corrective_deed": bool(corrective_deed_note),
                    "external_shura": external_shura_ok, "ts": datetime.now(timezone.utc).isoformat()})
        h["log"] = json.dumps(log[-40:])
        self._save_hab(h)
        return {
            "ok": True, "bridge": "L10B -> ESC -> L10A (ready for upward spiral)" if was_down else "ESC maintenance completed",
            "habituation": self.habituation_summary(h),
            "next_step": "Log an UP practice via 'practice' to enter L10A; then feed polished sadr into S0/G0.",
            "disclaimer": HABIT_DISCLAIMER,
        }

    def habituation_summary(self, h: dict[str, Any]) -> dict[str, Any]:
        return {
            "momentum": h["momentum"], "streak_len": h["streak_len"],
            "esc_completed": bool(h["esc_completed"]),
            "active_loop": "L10B (downward spiral)" if h["momentum"] == "DOWN" else ("L10A (upward spiral)" if h["momentum"] == "UP" else "STEADY (crossroads NA_C)"),
        }
