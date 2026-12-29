#!/usr/bin/env python3
"""Fetch and verify the bundled Uthmani Quran cache directly from Quran.com API v4.

Pure stdlib. Writes skills/mufakkira/scripts/data/quran_core.json with exact verse_key
assertion on every fetch and a canonical SHA-256 integrity manifest. Deterministic:
re-running produces the exact same `verses` mapping and `sha256_verses_canonical`.
"""

import concurrent.futures
import hashlib
import json
import os
import re
import time
import urllib.request

KEYS = ["1:1", "1:2", "1:3", "1:4", "1:5", "1:6", "1:7", "2:30", "2:31", "2:32", "2:33", "2:75", "2:170", "2:171", "2:260", "2:261", "2:269", "3:7", "3:138", "3:191", "4:59", "4:82", "6:151", "11:120", "12:4", "12:6", "12:43", "12:53", "12:100", "12:111", "13:11", "13:17", "14:24", "15:39", "16:43", "16:78", "16:125", "17:36", "18:109", "19:17", "20:44", "20:114", "22:46", "22:73", "23:68", "24:35", "25:32", "29:43", "30:41", "31:27", "32:17", "33:40", "35:1", "35:8", "37:102", "37:103", "37:104", "37:105", "37:106", "37:107", "38:29", "39:22", "39:53", "41:53", "42:38", "42:51", "47:16", "47:24", "48:27", "49:6", "52:35", "52:36", "53:11", "53:28", "55:2", "55:4", "59:2", "67:23", "74:18", "74:19", "74:20", "75:2", "75:19", "83:14", "87:2", "87:3", "88:17", "88:18", "88:19", "88:20", "89:27", "91:7", "91:8", "91:9", "96:1", "96:2", "96:3", "96:4", "96:5", "112:1", "112:2", "112:3", "112:4", "114:4", "114:5"]

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "skills", "mufakkira", "scripts", "data", "quran_core.json")


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "mufakkira-cache-builder/1.0"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception:
            if attempt == 4:
                raise
            time.sleep(0.8 * (attempt + 1))


def fetch_one(k):
    s, a = map(int, k.split(":"))
    vd = get_json(f"https://api.quran.com/api/v4/verses/by_key/{k}?fields=text_uthmani")["verse"]
    assert vd["verse_key"] == k, f"API verse_key mismatch: {vd.get('verse_key')} != {k}"
    td = get_json(f"https://api.quran.com/api/v4/translations/20/by_ayah/{k}")["translations"]
    en = re.sub(r"<[^>]+>", "", td[0]["text"]).strip() if td else ""
    return k, {
        "surah": s, "ayah": a, "verse_key": k,
        "surah_name": NAMES[s],
        "text_uthmani": vd["text_uthmani"],
        "translation_en": en,
        "translation_en_name": "Saheeh International (Quran.com resource 20)",
    }


if __name__ == "__main__":
    chapters = get_json("https://api.quran.com/api/v4/chapters")["chapters"]
    COUNTS = {c["id"]: c["verses_count"] for c in chapters}
    NAMES = {c["id"]: c["name_simple"] for c in chapters}
    for k in KEYS:
        s, a = map(int, k.split(":"))
        if not (1 <= a <= COUNTS[s]):
            raise SystemExit(f"Invalid ayah reference in KEYS: {k}")

    verses = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for k, rec in ex.map(fetch_one, KEYS):
            verses[k] = rec

    # Ordered canonical dict by surah, ayah for deterministic sha256
    ordered = {k: verses[k] for k in sorted(verses, key=lambda x: tuple(map(int, x.split(":"))))}
    canon = json.dumps(ordered, ensure_ascii=False, sort_keys=True).encode("utf-8")
    payload = {
        "schema_version": 1,
        "source": "Quran.com API v4 (built by tools/build_quran_cache.py with exact verse_key assertion)",
        "uthmani_endpoint_template": "https://api.quran.com/api/v4/verses/by_key/{key}?fields=text_uthmani",
        "translation_endpoint_template": "https://api.quran.com/api/v4/translations/{resource_id}/by_ayah/{key}",
        "translation_resource_id": 20,
        "translation_name": "Saheeh International",
        "license_note": "Quran Arabic text is Uthmani script from Quran.com open API. English translation is Saheeh International; always keep translation attribution separate from Arabic.",
        "count": len(ordered),
        "verses": ordered,
        "chapter_verse_counts": {str(k): v for k, v in sorted(COUNTS.items())},
        "chapter_names": {str(k): v for k, v in sorted(NAMES.items())},
        "sha256_verses_canonical": hashlib.sha256(canon).hexdigest(),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print(json.dumps({"written": OUT, "count": payload["count"],
                      "sha256_verses_canonical": payload["sha256_verses_canonical"]}, indent=2))
