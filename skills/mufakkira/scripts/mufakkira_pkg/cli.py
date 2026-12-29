"""Mufakkira CLI — JSON-in / JSON-out interface over SessionEngine (pure stdlib).

Design goals for hosted agent sandboxes (FUSE read-only mounts):
  - Invoked explicitly as `python3 .../scripts/mufakkira.py <subcommand>` (never exec bit).
  - All stdout output is valid JSON (even errors print {"ok": false, ...} to stdout).
  - State lives in a writable SQLite DB resolved via --db, MUFAKKIRA_DB, or ./.mufakkira/.
  - Complex payloads accepted via --payload '{...}' or @file.json for JSON flags.
"""

from __future__ import annotations

import argparse
import ast
import inspect
import json
import os
import sqlite3
import sys
from typing import Any

from .engine import DATA_DIR, SessionEngine
from .loops import DOWN_PRACTICES, UP_PRACTICES
from .models import (
    EXIT_LANES, GateBlockedError, MufakkiraError, QuranUnavailableError,
)
from .providers import BUILTIN_SDK_GUIDE_SUMMARY, PluginRegistry


def str2bool(v: Any) -> bool:
    if isinstance(v, bool):
        return v
    s = str(v).strip().lower()
    if s in ("1", "true", "yes", "y", "haan"):
        return True
    if s in ("0", "false", "no", "n", "nahi"):
        return False
    raise ValueError(f"Expected boolean true/false, got {v!r}")


def load_json_arg(val: Any) -> Any:
    if val is None or isinstance(val, (dict, list)):
        return val
    s = str(val).strip()
    if s.startswith("@"):
        with open(s[1:], encoding="utf-8") as f:
            raw = f.read()
    else:
        raw = s
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Safe literal fallback for LLM Python-style booleans/quotes (ast.literal_eval never executes code)
        val = ast.literal_eval(raw)
        if isinstance(val, (dict, list, str, int, float, bool, type(None))):
            return val
        raise


def csv_list(s: Any) -> list[str]:
    if s is None:
        return []
    if isinstance(s, list):
        return [str(x).strip() for x in s if str(x).strip()]
    raw = str(s)
    if raw.strip().startswith("["):
        try:
            return csv_list(json.loads(raw))
        except Exception:
            pass
    sep = ";" if ";" in raw else ","
    return [x.strip() for x in raw.split(sep) if x.strip()]


def call_method(engine: SessionEngine, method_name: str, args: argparse.Namespace,
                base_kwargs: dict[str, Any]) -> Any:
    payload = load_json_arg(getattr(args, "payload", None)) or {}
    if getattr(args, "payload_file", None):
        with open(args.payload_file, encoding="utf-8") as f:
            payload = {**payload, **json.load(f)}
    kwargs = {k: v for k, v in base_kwargs.items() if v is not None}
    for k, v in payload.items():
        if v is not None or k in payload:
            kwargs[k] = v
    fn = getattr(engine, method_name)
    sig = inspect.signature(fn)
    allowed = set(sig.parameters.keys())
    unknown = set(kwargs.keys()) - allowed
    if unknown:
        raise ValueError(f"Unexpected parameter(s) {sorted(unknown)} for '{method_name}'. Allowed parameters: {sorted(allowed)}")
    return fn(**kwargs)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="mufakkira",
        description="Mufakkira — Quranic creativity, imagination & Furqan reasoning engine (JSON output on every command).",
    )
    p.add_argument("--db", default=None, help="Writable SQLite DB path (default: MUFAKKIRA_DB or ./.mufakkira/mufakkira.db)")
    p.add_argument("--offline", action="store_true", help="Never call network APIs; use bundled verified Quran cache and local DB only")
    p.add_argument("--plugin-file", action="append", default=[], help="Load an extension plugin .py file (repeatable, explicit local path)")
    p.add_argument("--plugins-manifest", default=None, help="JSON manifest listing plugin files to load")
    p.add_argument("--disable-plugin", action="append", default=[], help="Temporarily disable a named plugin for this run")

    sub = p.add_subparsers(dest="command", required=True)

    def add(name, **kw):
        sp = sub.add_parser(name, **kw)
        sp.add_argument("--payload", default=None, help="JSON object string or @file.json merged into method kwargs")
        sp.add_argument("--payload-file", default=None, help="Path to JSON file with method kwargs")
        return sp

    s = add("init", help="S0: Create session and run G0 sadr-openness gate")
    s.add_argument("--goal"); s.add_argument("--intention")
    s.add_argument("--author-id", dest="author_id")
    s.add_argument("--session-id", dest="session_id")
    s.add_argument("--open-to-refutation", dest="open_to_refutation")
    s.add_argument("--open-to-shura", dest="open_to_shura")

    s = add("t0", help="S0 recovery: Tazkiya & sadr-sharh -> re-run G0 (records L0 loop event)")
    s.add_argument("--session", dest="session_id"); s.add_argument("--action-note", dest="action_note")
    s.add_argument("--intention"); s.add_argument("--open-to-refutation", dest="open_to_refutation")
    s.add_argument("--open-to-shura", dest="open_to_shura"); s.add_argument("--hygiene-evidence", dest="hygiene_evidence")

    s = add("ingest", help="S1: Ingest I1_WAHY | I2_SENSE | I3_FITRA_HABIT | I4_KHABAR | I5_INNER")
    s.add_argument("--session", dest="session_id"); s.add_argument("--kind"); s.add_argument("--summary")
    s.add_argument("--verse-keys", dest="verse_keys"); s.add_argument("--evidence-json", dest="evidence_receipts")
    s.add_argument("--observation-method", dest="observation_method")
    s.add_argument("--taqlid-basis", dest="taqlid_basis", action="store_true")
    s.add_argument("--tajriba-repeats", dest="tajriba_repeats", type=int)
    s.add_argument("--tags"); s.add_argument("--masum-claim", dest="masum_claim", action="store_true")
    s.add_argument("--caller-arabic", dest="caller_arabic")

    s = add("verify-input", help="L4 closure: supply tabyin evidence for an unverified I4 khabar")
    s.add_argument("--session", dest="session_id"); s.add_argument("--input-id", dest="input_id")
    s.add_argument("--evidence-json", dest="evidence_receipts"); s.add_argument("--note")

    s = add("recall", help="S2 Khayal/Hafiza FTS5 recall with epistemic provenance (L1 loop)")
    s.add_argument("--session", dest="session_id", required=False)
    s.add_argument("--query", required=True); s.add_argument("--limit", type=int)

    s = add("remember", help="Store note/case into Khayal/Hafiza memory with an epistemic label")
    s.add_argument("--title", required=True); s.add_argument("--content", required=True)
    s.add_argument("--kind", default="LESSON"); s.add_argument("--tags", default="")
    s.add_argument("--source-ref", default=""); s.add_argument("--label", default="ZANN")

    s = add("synthesize", help="S3-S4: Creative workshop (Ta'lif, Tafsil, Mathal+limits, terms, Bayan)")
    s.add_argument("--session", dest="session_id"); s.add_argument("--kind"); s.add_argument("--claim")
    s.add_argument("--ta-lif", dest="ta_lif"); s.add_argument("--tafsil"); s.add_argument("--bayan")
    s.add_argument("--input-ids", dest="input_ids"); s.add_argument("--mathal"); s.add_argument("--mathal-limits", dest="mathal_limits")
    s.add_argument("--terms-json", dest="terms"); s.add_argument("--rework-of", dest="rework_of")
    s.add_argument("--ta-bir-note", dest="ta_bir_note"); s.add_argument("--intent-mode", dest="intent_mode")
    s.add_argument("--flags-json", dest="flags")

    s = add("verify", help="S5: Track A (premise grades + formal Mantiq + R5 ikhtilaf) and/or Track B (D1-D2)")
    s.add_argument("--session", dest="session_id"); s.add_argument("--candidate", dest="candidate_id")
    s.add_argument("--track"); s.add_argument("--premises-json", dest="premises")
    s.add_argument("--syllogism-json", dest="syllogism"); s.add_argument("--prop-json", dest="prop")
    s.add_argument("--claim-formal", dest="claim_formal"); s.add_argument("--inference-mode", dest="inference_mode")
    s.add_argument("--direct-text-only", dest="direct_text_only")
    s.add_argument("--personal-inner-only", dest="personal_inner_only")
    s.add_argument("--track-b-json", dest="track_b"); s.add_argument("--macro-consistency-ok", dest="macro_consistency_ok")

    s = add("furqan", help="S6: Run F1-F4 Furqan firewall (non-overridable F1, L7/L8 loops, O5 quarantine)")
    s.add_argument("--session", dest="session_id"); s.add_argument("--candidate", dest="candidate_id")
    s.add_argument("--f1-json", dest="f1"); s.add_argument("--f2-json", dest="f2")
    s.add_argument("--f3-json", dest="f3"); s.add_argument("--f4-json", dest="f4")
    s.add_argument("--ta-bir-note", dest="ta_bir_note")

    s = add("settle", help="S7-S8: Y1 confidence label, Y2 sukun & emit O1-O6 (or Tawaqquf via --request-tawaqquf)")
    s.add_argument("--session", dest="session_id"); s.add_argument("--candidate", dest="candidate_id")
    s.add_argument("--request-tawaqquf", dest="request_tawaqquf", action="store_true")
    s.add_argument("--test-plan-json", dest="test_plan"); s.add_argument("--khilafa-plan-json", dest="khilafa_plan")
    s.add_argument("--o6-reflection", dest="o6_reflection"); s.add_argument("--author-reason", dest="author_reason")

    s = add("shura-brief", help="Generate blind external-critic prompt packet (strips author rationalizations)")
    s.add_argument("--session", dest="session_id"); s.add_argument("--candidate", dest="candidate_id")

    s = add("shura-record", help="Record external critic receipt (critic_id != session author_id counts as external)")
    s.add_argument("--session", dest="session_id"); s.add_argument("--candidate", dest="candidate_id")
    s.add_argument("--critic-id", dest="critic_id"); s.add_argument("--verdict")
    s.add_argument("--objections-json", dest="objections"); s.add_argument("--blocking")

    s = add("loop", help="Record a loop turn with fingerprint-verified novelty (enforces 3-turn HALT)")
    s.add_argument("--session", dest="session_id"); s.add_argument("--loop", dest="loop_id")
    s.add_argument("--action"); s.add_argument("--evidence-items", dest="evidence_items")
    s.add_argument("--structural-key", dest="structural_key"); s.add_argument("--note")
    s.add_argument("--novelty-claim", dest="novelty_claim")

    s = add("exit-loop", help="Exit a loop via TAWAQQUF | SMALL_AMAL | DHIKR_TAZKIYA | SHURA | VERIFIED_CONVERGENCE")
    s.add_argument("--session", dest="session_id"); s.add_argument("--loop", dest="loop_id")
    s.add_argument("--lane"); s.add_argument("--note"); s.add_argument("--critic-id", dest="critic_id")

    s = add("reopen-loop", help="Reopen a halted/exited loop with genuinely new external input (max 2 reopens)")
    s.add_argument("--session", dest="session_id"); s.add_argument("--loop", dest="loop_id")
    s.add_argument("--external-input-items", dest="external_input_items"); s.add_argument("--note")

    s = add("practice", help="Record moral-habit practice (L10A upward or L10B downward spiral — self-audit proxy only)")
    s.add_argument("--session", dest="session_id"); s.add_argument("--kind"); s.add_argument("--note")

    s = add("esc", help="L10B -> ESC -> L10A bridge (Tawba/Dhikr + corrective deed or external Shura)")
    s.add_argument("--session", dest="session_id"); s.add_argument("--tawba-dhikr-note", dest="tawba_dhikr_note")
    s.add_argument("--corrective-deed-note", dest="corrective_deed_note"); s.add_argument("--shura-critic-id", dest="shura_critic_id")

    s = add("loops", help="List loop specs or show a session's loop states")
    s.add_argument("--session", dest="session_id", required=False); s.add_argument("--show")

    add("stages", help="Show S0-S8 stage specifications from verified pack data")
    s = add("philosophers", help="Show philosopher-to-workflow mapping (14 thinkers)")
    s.add_argument("--name")

    s = add("quran", help="Exact Uthmani Arabic (plus optional translation) from verified QuranProvider — never model-typed")
    s.add_argument("--key", help="Single/range/list e.g. '55:4', '2:30-31', '2:30,17:36'")
    s.add_argument("--translation-id", dest="translation_id", type=int, default=20)

    s = add("tafsir", help="Attributed tafsir separate from Quran Arabic (Quran.com API or quran-tafsir-skill corpus)")
    s.add_argument("--key", required=True); s.add_argument("--tafsir-id", dest="tafsir_id", type=int, default=169)
    s.add_argument("--corpus-jsonl", dest="corpus_jsonl"); s.add_argument("--corpus-db", dest="corpus_db")

    add("plugins", help="List active extension plugins and monotonic-safety SDK rules")
    add("schema", help="Return machine-readable command parameter schema and allowed enums")
    add("selftest", help="Run built-in deterministic offline safety & logic self-tests (no network)")

    s = add("report", help="Full session audit report (JSON, Markdown or Mermaid of executed trace)")
    s.add_argument("--session", dest="session_id"); s.add_argument("--format", default="json")
    s.add_argument("--fetch-tafsir", dest="fetch_tafsir", action="store_true")
    s.add_argument("--tafsir-id", dest="tafsir_id", type=int, default=169)

    add("pipeline", help="One-shot ordered run from a full JSON spec (still executes every stage & gate in order)")
    return p


def _author_of(engine: SessionEngine, session_id: str) -> str:
    try:
        return engine._get_session(session_id)["author_id"]
    except Exception:
        return "default-author"


def _shura_validator(engine: SessionEngine, session_id: str):
    def valid(critic_id: str) -> bool:
        with engine._conn() as c:
            r = c.execute(
                "SELECT 1 FROM shura_records WHERE session_id=? AND critic_id=? AND is_external=1 LIMIT 1",
                (session_id, critic_id),
            ).fetchone()
        return r is not None
    return valid


def run_pipeline(engine: SessionEngine, spec: dict[str, Any]) -> dict[str, Any]:
    """Execute a complete ordered spec, stopping cleanly at the first blocked gate."""
    trace: list[dict[str, Any]] = []
    sid_holder: dict[str, str] = {}
    steps = [
        ("init", lambda: engine.new_session(
            goal=spec["goal"], intention=spec.get("intention", spec["goal"]),
            open_to_refutation=spec.get("open_to_refutation", True),
            open_to_shura=spec.get("open_to_shura", True),
            author_id=spec.get("author_id", "default-author"),
            session_id=spec.get("session_id"),
        )),
    ]
    try:
        r = steps[0][1]()
        trace.append({"step": "init_S0_G0", "result": r})
        sid = r["session_id"]
        sid_holder["sid"] = sid
        if not r["g0"]["passed"]:
            return {"completed": False, "halted_at": "G0", "session_id": sid, "trace": trace,
                    "message": "G0 failed — complete t0 recovery before running inputs."}
        for i, inp in enumerate(spec.get("inputs", []), 1):
            inp = dict(inp)
            inp["session_id"] = sid
            ir = engine.ingest(**inp)
            trace.append({"step": f"ingest_{i}", "result": ir})
        for i, syn in enumerate(spec.get("syntheses", []), 1):
            syn = dict(syn)
            syn["session_id"] = sid
            syn_kw = {k: v for k, v in syn.items() if k in inspect.signature(engine.synthesize).parameters}
            sr = engine.synthesize(**syn_kw)
            trace.append({"step": f"synthesize_{i}", "result": sr})
            cid = sr["candidate_id"]
            if "verify" in syn:
                vkw = dict(syn["verify"])
                vkw["session_id"] = sid
                vkw["candidate_id"] = cid
                vr = engine.verify(**vkw)
                trace.append({"step": f"verify_{i}", "result": vr})
            if "furqan" in syn:
                fkw = dict(syn["furqan"])
                fkw["session_id"] = sid
                fkw["candidate_id"] = cid
                fr = engine.furqan(**fkw)
                trace.append({"step": f"furqan_{i}", "result": fr})
            if "settle" in syn or sr.get("auto_settle"):
                skw = dict(syn.get("settle") or {})
                skw["session_id"] = sid
                skw["candidate_id"] = cid
                try:
                    st = engine.settle(**skw)
                    trace.append({"step": f"settle_{i}", "result": st})
                except GateBlockedError as ge:
                    trace.append({"step": f"settle_{i}_BLOCKED", "blocked": True, "reason": str(ge)})
                    continue
        rep = engine.build_report(sid)
        return {"completed": True, "session_id": sid, "trace": trace, "summary_markdown": engine.markdown_summary(sid), "report": rep}
    except Exception as e:
        return {
            "completed": False, "halted_by_error": type(e).__name__, "message": str(e),
            "session_id": sid_holder.get("sid"), "trace": trace,
            "hint": "Pipeline halted at a real stage/gate boundary. Inspect trace and run targeted recovery commands.",
        }


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    # Offline read-only commands that don't need DB setup failure
    plugins = PluginRegistry()
    plugin_load_error = None
    try:
        for pf in args.plugin_file:
            plugins.load_file(pf)
        if args.plugins_manifest:
            plugins.load_manifest(args.plugins_manifest)
        for dn in args.disable_plugin:
            plugins.disabled.add(dn)
    except Exception as e:
        plugin_load_error = str(e)

    try:
        engine = SessionEngine(db_path=args.db, plugins=plugins, offline=bool(args.offline))
        c = args.command

        if c == "init":
            res = call_method(engine, "new_session", args, {
                "goal": args.goal, "intention": args.intention, "author_id": args.author_id,
                "session_id": args.session_id,
                "open_to_refutation": str2bool(args.open_to_refutation) if args.open_to_refutation is not None else True,
                "open_to_shura": str2bool(args.open_to_shura) if args.open_to_shura is not None else True,
            })
        elif c == "t0":
            res = call_method(engine, "t0_recovery", args, {
                "session_id": args.session_id, "action_note": args.action_note, "intention": args.intention,
                "open_to_refutation": str2bool(args.open_to_refutation) if args.open_to_refutation is not None else None,
                "open_to_shura": str2bool(args.open_to_shura) if args.open_to_shura is not None else None,
                "hygiene_evidence": csv_list(args.hygiene_evidence) if args.hygiene_evidence else None,
            })
        elif c == "ingest":
            res = call_method(engine, "ingest", args, {
                "session_id": args.session_id, "kind": args.kind, "summary": args.summary,
                "verse_keys": args.verse_keys,
                "evidence_receipts": load_json_arg(args.evidence_receipts) if args.evidence_receipts else None,
                "observation_method": args.observation_method, "taqlid_basis": args.taqlid_basis,
                "tajriba_repeats": args.tajriba_repeats, "tags": csv_list(args.tags) if args.tags else None,
                "masum_claim": args.masum_claim, "caller_arabic": args.caller_arabic,
            })
        elif c == "verify-input":
            res = engine.verify_khabar(args.session_id, args.input_id, load_json_arg(args.evidence_receipts) or [], note=args.note or "")
        elif c == "recall":
            if args.session_id:
                res = engine.recall(args.session_id, args.query, limit=args.limit or 6)
            else:
                res = engine.memory.recall(args.query, limit=args.limit or 6)
        elif c == "remember":
            res = engine.remember_note(args.title, args.content, kind=args.kind, tags=args.tags,
                                       source_ref=args.source_ref, epistemic_label=args.label)
        elif c == "synthesize":
            tafsil_val = args.tafsil
            if isinstance(tafsil_val, str) and ";" not in tafsil_val and "," in tafsil_val:
                tafsil_val = csv_list(tafsil_val)
            elif isinstance(tafsil_val, str) and ";" in tafsil_val:
                tafsil_val = [p.strip() for p in tafsil_val.split(";") if p.strip()]
            res = call_method(engine, "synthesize", args, {
                "session_id": args.session_id, "kind": args.kind, "claim": args.claim,
                "ta_lif": args.ta_lif, "tafsil": tafsil_val, "bayan": args.bayan,
                "input_ids": csv_list(args.input_ids) if args.input_ids else None,
                "mathal": args.mathal or "", "mathal_limits": args.mathal_limits or "",
                "terms": load_json_arg(args.terms) if args.terms else None,
                "rework_of": args.rework_of, "ta_bir_note": args.ta_bir_note or "",
                "intent_mode": args.intent_mode or "tafakkur",
                "flags": load_json_arg(args.flags) if args.flags else None,
            })
        elif c == "verify":
            res = call_method(engine, "verify", args, {
                "session_id": args.session_id, "candidate_id": args.candidate_id,
                "track": args.track or "auto",
                "premises": load_json_arg(args.premises) if args.premises else None,
                "syllogism": load_json_arg(args.syllogism) if args.syllogism else None,
                "prop": load_json_arg(args.prop) if args.prop else None,
                "claim_formal": args.claim_formal,
                "inference_mode": args.inference_mode or "DEDUCTIVE",
                "direct_text_only": str2bool(args.direct_text_only) if args.direct_text_only is not None else False,
                "personal_inner_only": str2bool(args.personal_inner_only) if args.personal_inner_only is not None else False,
                "track_b": load_json_arg(args.track_b) if args.track_b else None,
                "macro_consistency_ok": str2bool(args.macro_consistency_ok) if args.macro_consistency_ok is not None else True,
            })
        elif c == "furqan":
            res = call_method(engine, "furqan", args, {
                "session_id": args.session_id, "candidate_id": args.candidate_id,
                "f1": load_json_arg(args.f1) if args.f1 else None,
                "f2": load_json_arg(args.f2) if args.f2 else None,
                "f3": load_json_arg(args.f3) if args.f3 else None,
                "f4": load_json_arg(args.f4) if args.f4 else None,
                "ta_bir_note": args.ta_bir_note,
            })
        elif c == "settle":
            res = call_method(engine, "settle", args, {
                "session_id": args.session_id, "candidate_id": args.candidate_id,
                "request_tawaqquf": True if args.request_tawaqquf else None,
                "test_plan": load_json_arg(args.test_plan) if args.test_plan else None,
                "khilafa_plan": load_json_arg(args.khilafa_plan) if args.khilafa_plan else None,
                "o6_reflection": args.o6_reflection, "author_reason": args.author_reason,
            })
        elif c == "shura-brief":
            res = engine.shura_brief(args.session_id, args.candidate_id)
        elif c == "shura-record":
            res = engine.shura_record(
                args.session_id, args.critic_id, args.verdict,
                objections=load_json_arg(args.objections) if args.objections else None,
                blocking=str2bool(args.blocking) if args.blocking is not None else None,
                candidate_id=args.candidate_id,
            )
        elif c == "loop":
            res = engine.loops.record_event(
                session_id=args.session_id, loop_id=args.loop_id, action=args.action or "loop turn",
                evidence_items=csv_list(args.evidence_items) if args.evidence_items else (load_json_arg(args.evidence_items) if args.evidence_items else []),
                structural_key=args.structural_key or "", note=args.note or "",
                novelty_claim=str2bool(args.novelty_claim) if args.novelty_claim is not None else None,
                author_id=_author_of(engine, args.session_id),
            )
        elif c == "exit-loop":
            res = engine.loops.exit_loop(
                args.session_id, args.loop_id, args.lane, note=args.note or "",
                critic_id=args.critic_id, author_id=_author_of(engine, args.session_id),
                shura_validator=_shura_validator(engine, args.session_id),
            )
        elif c == "reopen-loop":
            items = args.external_input_items
            items_l = load_json_arg(items) if (items and str(items).strip().startswith("[")) else csv_list(items)
            res = engine.loops.reopen_from_exit(args.session_id, args.loop_id, items_l or [], note=args.note or "")
        elif c == "practice":
            res = engine.loops.record_practice(args.session_id, args.kind, note=args.note or "")
        elif c == "esc":
            res = engine.loops.complete_esc(
                args.session_id, args.tawba_dhikr_note or "",
                corrective_deed_note=args.corrective_deed_note or "",
                shura_critic_id=args.shura_critic_id,
                author_id=_author_of(engine, args.session_id),
            )
        elif c == "loops":
            if args.session_id:
                out = {"session_id": args.session_id, "loops": engine.loops.session_loops(args.session_id)}
                if args.show:
                    out["spec"] = engine.loops.specs.get(args.show.upper())
                res = out
            elif args.show:
                res = engine.loops.specs.get(args.show.upper()) or {"error": f"Unknown loop {args.show}"}
            else:
                res = {"loops": list(engine.loops.specs.values()),
                       "halt_constants": {"no_novelty_halting_streak": 3, "max_reopens": 2}}
        elif c == "stages":
            with open(os.path.join(DATA_DIR, "stages_spec.json"), encoding="utf-8") as f:
                res = json.load(f)
        elif c == "philosophers":
            with open(os.path.join(DATA_DIR, "philosophers_spec.json"), encoding="utf-8") as f:
                all_p = json.load(f)["philosophers"]
            if args.name:
                q = args.name.lower()
                all_p = [p for p in all_p if q in p["thinker"].lower() or q in p["contribution"].lower()]
            res = {"philosophers": all_p, "count": len(all_p)}
        elif c == "quran":
            if not args.key:
                raise ValueError("quran requires --key (e.g. '55:4' or '2:30-31,17:36')")
            verses = engine.quran.get_many(args.key, translation_id=args.translation_id, offline=engine.offline)
            res = {
                "count": len(verses), "verses": verses,
                "usage_rule": "Quote quran_arabic verbatim from this JSON. Never merge translation.text into Arabic and never paraphrase Arabic orthography.",
            }
        elif c == "tafsir":
            res = engine.tafsir.get_tafsir(
                args.key, tafsir_id=args.tafsir_id, offline=engine.offline,
                corpus_jsonl=args.corpus_jsonl, corpus_db=args.corpus_db,
            )
        elif c == "plugins":
            res = {"plugins": plugins.list_plugins(), "load_error": plugin_load_error,
                   "sdk_contract": BUILTIN_SDK_GUIDE_SUMMARY,
                   "built_in_providers": ["QuranProvider (cache SHA-256 + Quran.com API)", "TafsirProvider (Quran.com + quran-tafsir-skill JSONL/SQLite)", "KhayalHafizaStore (SQLite FTS5)", "LogicEngine (syllogistics + DPLL SAT)", "LoopController (L0-L12 + ESC)"]}
        elif c == "schema":
            res = _build_schema_doc()
        elif c == "selftest":
            from .selftest import run_selftest
            res = run_selftest()
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0 if res.get("ok") else 1
        elif c == "report":
            fmt = (args.format or "json").lower()
            if fmt == "mermaid":
                print(engine.report_mermaid(args.session_id))
                return 0
            if fmt == "markdown":
                print(engine.markdown_summary(args.session_id))
                return 0
            res = engine.build_report(args.session_id, fetch_tafsir=args.fetch_tafsir, tafsir_id=args.tafsir_id)
        elif c == "pipeline":
            spec = load_json_arg(args.payload) or {}
            if not spec and args.payload_file:
                with open(args.payload_file, encoding="utf-8") as f:
                    spec = json.load(f)
            if not spec:
                raise ValueError("pipeline requires --payload (JSON object or @file.json) or --payload-file")
            res = run_pipeline(engine, spec)
        else:
            raise ValueError(f"Unhandled command {c}")

        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    except GateBlockedError as e:
        print(json.dumps({"ok": False, "error_type": "GateBlockedError", "message": str(e),
                          "hint": "This is an intentional workflow guardrail. Follow the prescribed stage/loop path; do not try to bypass it."},
                         ensure_ascii=False, indent=2))
        return 1
    except (QuranUnavailableError, MufakkiraError, ValueError, KeyError, FileNotFoundError) as e:
        print(json.dumps({"ok": False, "error_type": type(e).__name__, "message": str(e)},
                         ensure_ascii=False, indent=2))
        return 1
    except Exception as e:
        print(json.dumps({"ok": False, "error_type": type(e).__name__, "message": str(e),
                          "hint": "Unexpected error — check --payload parameter names with the 'schema' command."},
                         ensure_ascii=False, indent=2))
        return 1


def _build_schema_doc() -> dict[str, Any]:
    return {
        "engine": "Mufakkira 1.0.0 (pure Python stdlib, JSON stdout)",
        "global_flags": {
            "--db": "SQLite path (or env MUFAKKIRA_DB; default ./.mufakkira/mufakkira.db). Never inside skill dir.",
            "--offline": "Disables network calls; uses 105 bundled SHA-256-verified Uthmani ayat + local DB only.",
            "--plugin-file": "Explicit local .py extension path (repeatable).",
            "--plugins-manifest": "JSON manifest listing extension plugin files.",
        },
        "json_argument_convention": "Flags ending in -json accept a JSON string or @/path/to/file.json. Most write commands also accept --payload '{...}' or --payload-file path.",
        "enums": {
            "input_kind": ["I1_WAHY", "I2_SENSE", "I3_FITRA_HABIT", "I4_KHABAR", "I5_INNER"],
            "candidate_kind": ["PROPOSITION (truth claim -> Track A)", "SYMBOL (parable/dream/metaphor -> Track B + F3 Ta'bir)", "CRAFT (design/poem/artifact -> Track B)"],
            "premise_grade": [e.value for e in __import__("mufakkira_pkg.models", fromlist=["PremiseGrade"]).PremiseGrade],
            "dispositions": ["QATI (O1)", "ZANN (O2 + L9 test plan)", "TAKHYIL (O3)", "TAWAQQUF (W1 register)", "MARDUD (O5 quarantine)"],
            "exit_lanes": list(EXIT_LANES) + ["VERIFIED_CONVERGENCE"],
            "loop_ids": ["L0", "L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8", "L9", "L10A", "L10B", "L11", "L11A", "L12"],
            "up_practices": sorted(UP_PRACTICES),
            "down_practices": sorted(DOWN_PRACTICES),
        },
        "track_a_verify_payload_example": {
            "session_id": "S-...", "candidate_id": "C1", "track": "A",
            "premises": [{"text": "All M are P", "grade": "BURHANI"}, {"text": "All S are M", "grade": "BURHANI"}],
            "syllogism": {"p1": ["A", "M", "P"], "p2": ["A", "S", "M"], "c": ["A", "S", "P"]},
            "inference_mode": "DEDUCTIVE",
        },
        "prop_formal_alternative": {
            "premises": ["A -> B", "A"], "claim_formal": "B", "inference_mode": "DEDUCTIVE",
        },
        "furqan_payload_example": {
            "session_id": "S-...", "candidate_id": "C1",
            "f1": {"wahy_boundary_clean": True},
            "f2": {"motive_flags": [], "muhasaba_note": "Checked ego vs evidence motive"},
            "f3": {"ta_bir_note": "...", "arbitration_note": "...", "literal_harm_checked": True},
            "f4": {"fruit": "tazkiya_benefit", "fruit_evidence": "Explains benefit recipients and harm safeguards"},
        },
        "pipeline_spec_example": {
            "goal": "...", "intention": "...", "author_id": "juber",
            "inputs": [{"kind": "I2_SENSE", "summary": "...", "observation_method": "...", "tajriba_repeats": 2}],
            "syntheses": [{
                "kind": "PROPOSITION", "claim": "...", "ta_lif": "...", "tafsil": ["part1", "part2"], "bayan": "...",
                "verify": {"premises": [{"text": "P1", "grade": "BURHANI"}], "prop": {"premises": ["P1"], "conclusion": "P1"}},
                "furqan": {"f1": {"wahy_boundary_clean": True}, "f2": {"motive_flags": [], "muhasaba_note": "clean"},
                           "f4": {"fruit": "tazkiya_benefit", "fruit_evidence": "benefit explained"}},
                "settle": {"o6_reflection": "optional inner reflection"},
            }],
        },
    }
