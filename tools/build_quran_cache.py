#!/usr/bin/env python3
"""Build skills/mufakkira/scripts/data/quran_core.json from Quran.com API v4.

Fetches exact Uthmani Arabic per verse key and verifies returned `verse_key`
so Arabic is never concatenated or reconstructed locally. Also records the
SHA-256 of the canonical verse map so offline bundles can self-verify.

Usage: python3 tools/build_quran_cache.py
"""
import concurrent.futures
import hashlib
import json
import pathlib
import re
import urllib.request

BASE = "https://api.quran.com/api/v4"
OUT = pathlib.Path(__file__).resolve().parent.parent / "skills" / "mufakkira" / "scripts" / "data" / "quran_core.json"

KEYS = [
    "1:1","1:2","1:3","1:4","1:5","1:6","1:7",
    "2:2","2:7","2:11","2:12","2:26","2:30","2:31","2:117","2:164","2:186","2:201","2:260","2:269","2:275","2:286",
    "3:7","3:19","3:103","3:159","3:190","3:191","3:193",
    "4:59","4:82","4:83","4:94","4:100",
    "5:48","5:90","5:101","5:105",
    "6:75","6:76","6:77","6:116","6:151",
    "7:11","7:12","7:13","7:16","7:17","7:26","7:179","7:201",
    "8:2","8:22","8:24","8:29","8:46","8:53",
    "9:36","9:119",
    "10:22","10:100","10:101",
    "11:88","11:118",
    "12:4","12:6","12:21","12:43","12:44","12:45","12:46","12:53","12:67","12:101","12:108",
    "13:11","13:19","13:28",
    "14:7","14:24","14:25","14:26",
    "15:16","15:47",
    "16:43","16:44","16:125",
    "17:11","17:14","17:36","17:53","17:84","17:89",
    "18:10","18:28","18:29","18:107","18:109",
    "20:114","20:116",
    "21:30","21:107",
    "22:46","22:73","22:74",
    "23:96","23:103","23:104","23:112","23:113","23:114",
    "24:35","24:39","24:43",
    "25:27","25:28","25:29","25:30","25:43","25:44","25:63",
    "26:83","26:84","26:87","26:88","26:89","26:192","26:193","26:194","26:195","26:224","26:225","26:226",
    "27:59","27:65","27:88",
    "28:10","28:11","28:12","28:13","28:14","28:15","28:24","28:26","28:27","28:28","28:38","28:56","28:68","28:83",
    "29:43","29:69",
    "30:8","30:29","30:30","30:41","30:58",
    "31:19","31:34",
    "32:7","32:9","32:17","32:26",
    "33:40","33:41","33:70",
    "34:11","34:12","34:13","34:14","34:46",
    "35:10","35:28","35:43",
    "36:12","36:78","36:79","36:80","36:81","36:82",
    "37:1","37:2","37:3","37:4","37:5","37:96","37:102","37:103","37:104","37:105",
    "38:20","38:29","38:32","38:34","38:41","38:44","38:45","38:46","38:72","38:73","38:74","38:75",
    "39:9","39:21","39:23","39:42","39:53",
    "40:56","40:57","40:58","40:78","40:82",
    "41:11","41:12","41:34","41:44","41:53",
    "42:11","42:13","42:15","42:21","42:38","42:40","42:51","42:52","42:53",
    "43:32","43:43","43:63","43:64","43:71","43:84","43:87","43:88","43:89","43:104",
    "44:3","44:4","44:29","44:38","44:39","44:40","44:41","44:42","44:43","44:44","44:45","44:46","44:52","44:53","44:54","44:55","44:56","44:57","44:58",
]
# Deduplicate while preserving order.
KEYS = list(dict.fromkeys(KEYS))


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "mufakkira-cache-builder/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch_one(k):
    vd = get_json(f"{BASE}/verses/by_key/{k}?fields=verse_key,chapter_id,verse_number,text_uthmani")["verse"]
    assert vd["verse_key"] == k, (k, vd["verse_key"])
    td = get_json(f"{BASE}/translations/20/by_ayah/{k}")["translations"][0]
    tr = re.sub(r"<[^>]+>", "", td["text"])
    return k, vd["text_uthmani"], tr


def main():
    chapters = get_json(f"{BASE}/chapters?language=en")["chapters"]
    cvc = {str(c["id"]): c["verses_count"] for c in chapters}
    cnames = {str(c["id"]): c["name_simple"] for c in chapters}
    out = {"chapters": cvc, "chapter_names": cnames, "verses": {}}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for k, ar, tr in ex.map(fetch_one, KEYS):
            out["verses"][k] = {"quran_ar": ar, "translation_en_saheeh": tr, "translation_id": 20}
    canonical = json.dumps(out["verses"], sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    out["sha256_verses_canonical"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"wrote": str(OUT), "ayah_count": len(out["verses"]), "sha256": out["sha256_verses_canonical"]}))


if __name__ == "__main__":
    main()
