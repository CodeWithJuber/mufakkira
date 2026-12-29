"""KhayalHafizaStore — SQLite + FTS5 associative memory (S2B Khayal, S2C Hafiza/Tadhakkur).

Epistemic provenance persistence rule:
  Memories are indexed with their stored epistemic label (QATI, ZANN, TAKHYIL, UNVERIFIED_KHABAR,
  NON_MASUM_INNER, REFLECTION...). Recall (tadhakkur) returns items WITH their label intact and
  explicitly warns that remembering a claim never upgrades its truth status. This prevents the
  classic AI memory failure where a guess stored on day 1 returns on day 2 as "known fact".
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
import threading
from datetime import datetime, timezone
from typing import Any

EP_LABELS = (
    "QATI", "ZANN", "TAKHYIL", "TAWAQQUF", "MARDUD",
    "UNVERIFIED_KHABAR", "NON_MASUM_INNER", "REFLECTION", "EMPIRICAL_RECEIPT",
)


class KhayalHafizaStore:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
        self._local = threading.local()
        with self._conn() as c:
            c.execute(
                """CREATE TABLE IF NOT EXISTS memory_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    kind TEXT NOT NULL,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    tags TEXT NOT NULL DEFAULT '',
                    source_ref TEXT NOT NULL DEFAULT '',
                    epistemic_label TEXT NOT NULL DEFAULT 'ZANN',
                    created_at TEXT NOT NULL
                )"""
            )
            c.execute(
                """CREATE VIRTUAL TABLE IF NOT EXISTS memory_fts USING fts5(
                    title, content, tags,
                    content='memory_items', content_rowid='id'
                )"""
            )

    def _conn(self) -> sqlite3.Connection:
        c = getattr(self._local, "conn", None)
        if c is None:
            c = sqlite3.connect(self.db_path, timeout=30)
            self._local.conn = c
        return c

    def remember(self, title: str, content: str, kind: str = "CASE", tags: str = "",
                 source_ref: str = "", epistemic_label: str = "ZANN",
                 session_id: str | None = None) -> dict[str, Any]:
        label = str(epistemic_label).upper()
        if label not in EP_LABELS:
            label = "ZANN"
        now = datetime.now(timezone.utc).isoformat()
        conn = self._conn()
        with conn:
            cur = conn.execute(
                "INSERT INTO memory_items (session_id, kind, title, content, tags, source_ref, epistemic_label, created_at) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (session_id, str(kind), str(title), str(content), str(tags), str(source_ref), label, now),
            )
            rid = cur.lastrowid
            conn.execute(
                "INSERT INTO memory_fts (rowid, title, content, tags) VALUES (?,?,?,?)",
                (rid, str(title), str(content), str(tags)),
            )
        return {
            "memory_id": rid, "title": title, "kind": kind, "epistemic_label": label,
            "source_ref": source_ref, "created_at": now,
            "provenance_notice": "Stored epistemic label travels with this memory on every future recall.",
        }

    @staticmethod
    def _fts_query(query: str) -> str:
        toks = re.findall(r"[A-Za-z0-9_؀-ۿ]+", str(query))
        if not toks:
            return '""'
        return " OR ".join('"' + t.replace('"', "") + '"' for t in toks[:24])

    def recall(self, query: str, limit: int = 6, kinds: list[str] | None = None) -> dict[str, Any]:
        limit = max(1, min(int(limit), 25))
        conn = self._conn()
        fts_q = self._fts_query(query)
        sql = (
            "SELECT m.id, m.session_id, m.kind, m.title, m.content, m.tags, m.source_ref, "
            "m.epistemic_label, m.created_at, bm25(memory_fts) AS rank "
            "FROM memory_fts f JOIN memory_items m ON m.id = f.rowid "
            "WHERE memory_fts MATCH ? "
        )
        params: list[Any] = [fts_q]
        if kinds:
            ph = ",".join("?" for _ in kinds)
            sql += f" AND m.kind IN ({ph}) "
            params.extend(kinds)
        sql += " ORDER BY rank LIMIT ?"
        params.append(limit)
        rows = conn.execute(sql, params).fetchall()
        results = []
        for r in rows:
            results.append({
                "memory_id": r[0], "session_id": r[1], "kind": r[2], "title": r[3],
                "content": r[4], "tags": r[5], "source_ref": r[6],
                "epistemic_label": r[7], "created_at": r[8], "bm25_rank": r[9],
            })
        return {
            "query": query,
            "count": len(results),
            "results": results,
            "tadhakkur_warning": (
                "Recall (tadhakkur) retrieves stored forms and their original epistemic_label. "
                "Remembering an item does NOT upgrade a ZANN, UNVERIFIED_KHABAR or NON_MASUM_INNER "
                "item to QATI. Re-verify through S1C / Track A before citing as fact."
            ),
        }
