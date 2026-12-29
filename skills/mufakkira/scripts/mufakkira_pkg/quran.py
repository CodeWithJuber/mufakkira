"""QuranProvider — exact Uthmani Arabic retrieval only (never model-reconstructed).

Sources in strict priority order:
  1. Bundled data/quran_core.json (105 workflow ayat fetched live from Quran.com API at
     build time; SHA-256 integrity-verified on load). Includes Saheeh International (20).
  2. Local SQLite cache (for ayat fetched live in earlier sessions).
  3. Live Quran.com API v4 (/verses/by_key/{key}?fields=text_uthmani and
     /translations/{resource_id}/by_ayah/{key}) with exact verse_key assertion.

If offline and an ayah is not cached, raises QuranUnavailableError. Callers are never
allowed to supply Arabic text that gets relabeled as I1_WAHY revelation.
"""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import threading
import urllib.request
from datetime import datetime, timezone
from typing import Any

from .models import DataIntegrityError, QuranUnavailableError

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# Verified from live Quran.com /api/v4/resources/translations?language=... at build time.
KNOWN_TRANSLATIONS = {
    20: ("Saheeh International", "english"),
    19: ("Mohammed Marmaduke Pickthall", "english"),
    22: ("Abdullah Yusuf Ali", "english"),
    84: ("Mufti Taqi Usmani (English)", "english"),
    85: ("M.A.S. Abdel Haleem", "english"),
    95: ("A. Maududi (Tafhim commentary)", "english"),
    149: ("Fadel Soliman, Bridges", "english"),
    54: ("Muhammad Junagarhi", "urdu"),
    234: ("Fatah Muhammad Jalandhari", "urdu"),
    97: ("Syed Abu Ali Maududi (Tafheem e Qur'an)", "urdu"),
}


def normalize_digits(s: str) -> str:
    table = {ord("٠") + i: str(i) for i in range(10)}
    table.update({ord("۰") + i: str(i) for i in range(10)})
    return s.translate(table)


def parse_verse_key(key: str) -> tuple[int, int]:
    k = normalize_digits(str(key).strip())
    if ":" not in k:
        raise ValueError(f"Invalid verse key {key!r}; expected 'surah:ayah' e.g. '55:4'")
    s_s, a_s = k.split(":", 1)
    if not (s_s.isdigit() and a_s.isdigit()):
        raise ValueError(f"Non-numeric verse key {key!r}")
    s, a = int(s_s), int(a_s)
    if not (1 <= s <= 114) or a < 1:
        raise ValueError(f"Verse key out of surah/ayah bounds: {key!r}")
    return s, a


def _http_json(url: str, timeout: int = 20) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "mufakkira-plugin/1.0 (+https://github.com/CodeWithJuber/mufakkira)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


class QuranProvider:
    def __init__(self, db_path: str | None = None, data_dir: str = DATA_DIR) -> None:
        self.data_path = os.path.join(data_dir, "quran_core.json")
        self.bundle_loaded = os.path.isfile(self.data_path)
        if self.bundle_loaded:
            with open(self.data_path, encoding="utf-8") as f:
                self.bundle = json.load(f)
            canon = json.dumps(self.bundle["verses"], ensure_ascii=False, sort_keys=True).encode("utf-8")
            actual = hashlib.sha256(canon).hexdigest()
            expected = self.bundle["sha256_verses_canonical"]
            if actual != expected:
                raise DataIntegrityError(
                    f"Bundled Quran cache SHA-256 mismatch (expected {expected}, got {actual}). "
                    "Refusing to serve potentially altered Arabic text."
                )
            self.verses = self.bundle["verses"]
            self.ch_counts = {int(k): v for k, v in self.bundle.get("chapter_verse_counts", {}).items()}
            self.ch_names = self.bundle.get("chapter_names", {})
        else:
            # Source checkout before running tools/build_quran_cache.py — live API still works online
            self.bundle = {"count": 0, "verses": {}}
            self.verses = {}
            ch_url = "https://api.quran.com/api/v4/chapters"
            try:
                chs = _http_json(ch_url).get("chapters", [])
                self.ch_counts = {int(c["id"]): int(c["verses_count"]) for c in chs}
                self.ch_names = {str(c["id"]): c["name_simple"] for c in chs}
            except Exception:
                self.ch_counts = {}
                self.ch_names = {}
        self.db_path = db_path
        self._local = threading.local()
        if db_path:
            os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
            with self._conn() as c:
                c.execute(
                    """CREATE TABLE IF NOT EXISTS quran_cache (
                        verse_key TEXT NOT NULL,
                        translation_id INTEGER NOT NULL,
                        arabic TEXT NOT NULL,
                        translation_json TEXT,
                        fetched_at TEXT NOT NULL,
                        PRIMARY KEY (verse_key, translation_id)
                    )"""
                )

    def _conn(self) -> sqlite3.Connection:
        c = getattr(self._local, "conn", None)
        if c is None:
            c = sqlite3.connect(self.db_path, timeout=30)
            self._local.conn = c
        return c

    def _validate_key(self, key: str) -> str:
        s, a = parse_verse_key(key)
        if s in self.ch_counts and a > self.ch_counts[s]:
            raise ValueError(f"Surah {s} has only {self.ch_counts[s]} ayat; requested {key}")
        return f"{s}:{a}"

    def _translation_meta(self, tid: int) -> tuple[str, str]:
        return KNOWN_TRANSLATIONS.get(tid, (f"Quran.com translation resource {tid}", "unknown"))

    def get_verse(self, key: str, translation_id: int = 20, offline: bool = False) -> dict[str, Any]:
        vk = self._validate_key(key)
        s, a = parse_verse_key(vk)

        # 1. Bundled verified cache (Arabic always verified; translation 20 bundled)
        if vk in self.verses:
            rec = self.verses[vk]
            trans_obj = None
            if translation_id == 20:
                tname, tlang = self._translation_meta(20)
                trans_obj = {
                    "text": rec.get("translation_en") or None,
                    "resource_id": 20, "name": tname, "language": tlang,
                    "attribution": f"Translation: {tname} (Quran.com resource 20) — NOT Quran Arabic",
                }
            elif offline:
                if self.db_path:
                    row = self._conn().execute(
                        "SELECT translation_json FROM quran_cache WHERE verse_key=? AND translation_id=?",
                        (vk, translation_id),
                    ).fetchone()
                    if row and row[0]:
                        trans_obj = json.loads(row[0])
            else:
                trans_obj = self._fetch_translation(vk, translation_id)

            return {
                "verse_key": vk, "surah": s, "ayah": a,
                "surah_name": rec.get("surah_name") or self.ch_names.get(str(s), ""),
                "quran_arabic": rec["text_uthmani"],
                "arabic_script": "Uthmani",
                "arabic_source": "bundled-quran-com-api-verified-cache (sha256-verified)",
                "sha256_arabic": hashlib.sha256(rec["text_uthmani"].encode("utf-8")).hexdigest(),
                "translation": trans_obj,
                "locator_url": f"https://quran.com/{vk}",
                "api_url": f"https://api.quran.com/api/v4/verses/by_key/{vk}?fields=text_uthmani",
            }

        # 2. SQLite cache
        if self.db_path:
            row = self._conn().execute(
                "SELECT arabic, translation_json FROM quran_cache WHERE verse_key=? AND translation_id=?",
                (vk, translation_id),
            ).fetchone()
            if row and (row[1] or translation_id == 0):
                return self._make_record(vk, row[0], "sqlite-cache (originally Quran.com API v4)",
                                         json.loads(row[1]) if row[1] else None)
            elif row and translation_id != 20:
                # Arabic cached under this tid but translation missing? fetch/fallback safely below
                pass
            if offline:
                # Arabic may have been cached under translation_id=20 slot
                arow = self._conn().execute(
                    "SELECT arabic FROM quran_cache WHERE verse_key=? AND translation_id=20 LIMIT 1", (vk,)
                ).fetchone()
                if arow:
                    return self._make_record(vk, arow[0], "sqlite-cache (Arabic offline; requested translation unavailable offline)", None)

        if offline:
            raise QuranUnavailableError(
                f"Ayah {vk} is not in the 105-ayah offline verified cache and --offline is set. "
                "Do NOT write Arabic from memory: either run without --offline (fetches Quran.com API), "
                "or cite the reference 'Q " + vk + "' by number only without Arabic text."
            )

        # 3. Live Quran.com API
        d = _http_json(f"https://api.quran.com/api/v4/verses/by_key/{vk}?fields=text_uthmani")
        verse = d.get("verse", {})
        if verse.get("verse_key") != vk or not verse.get("text_uthmani"):
            raise QuranUnavailableError(f"Quran.com returned unexpected key/payload for {vk}: {verse.get('verse_key')}")
        arabic = verse["text_uthmani"]
        trans_obj = self._fetch_translation(vk, translation_id)
        if self.db_path:
            with self._conn() as c:
                c.execute(
                    "INSERT OR REPLACE INTO quran_cache VALUES (?,?,?,?,?)",
                    (vk, translation_id, arabic, json.dumps(trans_obj, ensure_ascii=False) if trans_obj else None,
                     datetime.now(timezone.utc).isoformat()),
                )
                if translation_id != 20:
                    # Also cache the Arabic with a null-translation slot so offline Arabic lookup works later
                    c.execute("INSERT OR IGNORE INTO quran_cache VALUES (?,?,?,?,?)",
                              (vk, 20, arabic, None, datetime.now(timezone.utc).isoformat()))
        return self._make_record(vk, arabic, "quran.com-api-live (exact verse_key verified)", trans_obj)

    def _fetch_translation(self, vk: str, tid: int) -> dict | None:
        if tid == 0:
            return None
        tname, tlang = self._translation_meta(tid)
        d = _http_json(f"https://api.quran.com/api/v4/translations/{tid}/by_ayah/{vk}")
        items = d.get("translations", [])
        text = None
        for it in items:
            if isinstance(it, dict) and it.get("text"):
                import re as _re
                text = _re.sub(r"<[^>]+>", "", it["text"]).strip()
                break
        return {
            "text": text, "resource_id": tid, "name": tname, "language": tlang,
            "attribution": f"Translation: {tname} (Quran.com resource {tid}) — NOT Quran Arabic",
        } if text else None

    def _make_record(self, vk: str, arabic: str, source: str, trans_obj: dict | None) -> dict[str, Any]:
        s, a = parse_verse_key(vk)
        return {
            "verse_key": vk, "surah": s, "ayah": a, "surah_name": self.ch_names.get(str(s), ""),
            "quran_arabic": arabic, "arabic_script": "Uthmani", "arabic_source": source,
            "sha256_arabic": hashlib.sha256(arabic.encode("utf-8")).hexdigest(),
            "translation": trans_obj,
            "locator_url": f"https://quran.com/{vk}",
            "api_url": f"https://api.quran.com/api/v4/verses/by_key/{vk}?fields=text_uthmani",
        }

    def get_many(self, spec: str, translation_id: int = 20, offline: bool = False, max_verses: int = 40) -> list[dict[str, Any]]:
        """Fetch comma-separated keys and ranges, e.g. '2:30-31,55:4'."""
        keys: list[str] = []
        for part in str(spec).split(","):
            p = normalize_digits(part.strip())
            if not p:
                continue
            if "-" in p:
                left, right = p.split("-", 1)
                s, a1 = parse_verse_key(left)
                if ":" in right:
                    s2, a2 = parse_verse_key(right)
                    if s2 != s:
                        raise ValueError("Range must stay within one surah")
                else:
                    if not right.isdigit():
                        raise ValueError(f"Bad range end in {part!r}")
                    a2 = int(right)
                if a2 < a1 or (a2 - a1) > max_verses:
                    raise ValueError(f"Range too large or inverted in {part!r} (max {max_verses})")
                for a in range(a1, a2 + 1):
                    keys.append(f"{s}:{a}")
            else:
                s, a = parse_verse_key(p)
                keys.append(f"{s}:{a}")
        # dedupe preserving order
        seen, uniq = set(), []
        for k in keys:
            if k not in seen:
                seen.add(k)
                uniq.append(k)
        if len(uniq) > max_verses:
            raise ValueError(f"Requested {len(uniq)} verses; max per call is {max_verses}")
        return [self.get_verse(k, translation_id=translation_id, offline=offline) for k in uniq]
