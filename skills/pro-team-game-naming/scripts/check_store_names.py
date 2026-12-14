#!/usr/bin/env python3
"""Check candidate game names against the Apple App Store and Google Play.

Prints one JSON document to stdout. Each name gets an overall verdict:
  red     exact title match with a game
  yellow  near match, exact match with a non-game app, popular game nearby,
          or a risky brand term inside the name
  green   nothing close found
  error   no store could be checked
A store/country that failed is listed in "unchecked_stores"; a green verdict
covers only the stores that were checked.

Usage:
  python check_store_names.py "Stack Rush" "Ember Drift"
  python check_store_names.py --countries us,vn --stdin < names.txt
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

SIMILARITY_THRESHOLD = 0.85
POPULAR_APPSTORE_RATINGS = 100_000
POPULAR_GOOGLEPLAY_INSTALLS = 10_000_000
MAX_MATCHES_PER_STORE = 3

# Google Play search results carry the category name, not its id.
# These are the Play Store game categories.
GOOGLE_PLAY_GAME_GENRES = {
    "action", "adventure", "arcade", "board", "card", "casino", "casual",
    "educational", "music", "puzzle", "racing", "role playing", "simulation",
    "sports", "strategy", "trivia", "word",
}

SEVERITY = {"green": 0, "yellow": 1, "red": 2}
DEFAULT_BRAND_FILE = Path(__file__).resolve().parent.parent / "references" / "risky-brand-terms.md"


# ---------------------------------------------------------------- text utils

def normalize(text: str) -> str:
    """Lowercase, strip accents and punctuation, collapse whitespace."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())


def title_head(title: str) -> str:
    """The brand part of a store title: 'Stack Rush: Block Puzzle' -> 'Stack Rush'."""
    return re.split(r"\s*[:|–—]\s*|\s+-\s+", title, maxsplit=1)[0]


def contains_phrase(haystack: str, needle: str) -> bool:
    """Whole-word phrase containment on normalized strings."""
    return bool(needle) and f" {needle} " in f" {haystack} "


def compare(candidate: str, title: str) -> tuple[str | None, float]:
    """Return ('exact' | 'near' | None, similarity) for one store title."""
    cand = normalize(candidate)
    full = normalize(title)
    head = normalize(title_head(title))
    cand_compact = cand.replace(" ", "")

    if cand in (full, head) or cand_compact in (full.replace(" ", ""), head.replace(" ", "")):
        return "exact", 1.0

    similarity = max(
        difflib.SequenceMatcher(None, cand, head).ratio(),
        difflib.SequenceMatcher(None, cand, full).ratio(),
    )
    if similarity >= SIMILARITY_THRESHOLD:
        return "near", similarity
    # Candidate sits inside an existing title ("Stack Rush 3D").
    if contains_phrase(full, cand):
        return "near", similarity
    # An existing multi-word brand sits inside the candidate ("Subway Surfers Run").
    if len(head.split()) >= 2 and contains_phrase(cand, head):
        return "near", similarity
    return None, similarity


def load_brand_terms(path: Path) -> list[str]:
    if not path.is_file():
        return []
    terms = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s*[-*]\s+(.+?)\s*(?:[—#].*)?$", line)
        if m:
            terms.append(m.group(1).strip())
    return terms


def find_brand_terms(candidate: str, terms: list[str]) -> list[str]:
    """Terms found as a phrase, or glued to the start/end of a word ('Blockcraft')."""
    cand = normalize(candidate)
    words = cand.split()
    hits = []
    for term in terms:
        t = normalize(term)
        if not t:
            continue
        if " " in t:
            if contains_phrase(cand, t) or t.replace(" ", "") in cand.replace(" ", ""):
                hits.append(term)
        elif any(w.startswith(t) or w.endswith(t) for w in words):
            hits.append(term)
    return hits


def parse_installs(installs: str | None) -> int:
    digits = re.sub(r"[^0-9]", "", installs or "")
    return int(digits) if digits else 0


# ---------------------------------------------------------------- store search

def search_appstore(name: str, country: str, limit: int) -> list[dict]:
    query = urllib.parse.urlencode(
        {"term": name, "country": country, "entity": "software", "limit": limit}
    )
    req = urllib.request.Request(
        f"https://itunes.apple.com/search?{query}",
        headers={"User-Agent": "pro-team-game-naming/1.0"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.load(resp)
    apps = []
    for item in data.get("results", []):
        genres = item.get("genres") or []
        ratings = item.get("userRatingCount") or 0
        apps.append({
            "title": item.get("trackName", ""),
            "developer": item.get("sellerName"),
            "genre": item.get("primaryGenreName"),
            "is_game": item.get("primaryGenreName") == "Games" or "Games" in genres,
            "popularity": f"{ratings:,} ratings",
            "popular": ratings >= POPULAR_APPSTORE_RATINGS,
            "url": item.get("trackViewUrl"),
        })
    return apps


def search_googleplay(name: str, country: str, limit: int) -> list[dict]:
    from google_play_scraper import search  # imported lazily: optional dependency

    apps = []
    for item in search(name, lang="en", country=country, n_hits=limit):
        genre = item.get("genre") or ""
        installs = item.get("installs")
        apps.append({
            "title": item.get("title", ""),
            "developer": item.get("developer"),
            "genre": genre,
            "is_game": genre.lower() in GOOGLE_PLAY_GAME_GENRES,
            "popularity": f"{installs} installs" if installs else "unknown",
            "popular": parse_installs(installs) >= POPULAR_GOOGLEPLAY_INSTALLS,
            "url": f"https://play.google.com/store/apps/details?id={item.get('appId')}",
        })
    return apps


STORES = {"appstore": search_appstore, "googleplay": search_googleplay}


def with_retry(fn, *args, attempts: int = 2, backoff: float = 2.0):
    for attempt in range(attempts):
        try:
            return fn(*args)
        except Exception:
            if attempt == attempts - 1:
                raise
            time.sleep(backoff)


# ---------------------------------------------------------------- verdicts

def judge(candidate: str, apps: list[dict]) -> dict:
    """Verdict for one candidate on one store/country."""
    matches = []
    for app in apps:
        kind, similarity = compare(candidate, app["title"])
        if not kind:
            continue
        if kind == "exact" and app["is_game"]:
            status, reason = "red", "exact match with a game"
        elif kind == "exact":
            status, reason = "yellow", f"exact match with a non-game app ({app['genre']})"
        elif app["is_game"] and app["popular"]:
            status, reason = "yellow", "near match with a popular game"
        else:
            status, reason = "yellow", "near match"
        matches.append({**app, "status": status, "reason": reason,
                        "similarity": round(similarity, 2)})

    matches.sort(key=lambda m: (SEVERITY[m["status"]], m["popular"], m["similarity"]), reverse=True)
    status = matches[0]["status"] if matches else "green"
    return {"status": status, "matches": matches[:MAX_MATCHES_PER_STORE]}


def worst(statuses: list[str]) -> str:
    known = [s for s in statuses if s in SEVERITY]
    if not known:
        return "error"
    return max(known, key=SEVERITY.get)


def check_names(names, stores, countries, limit, delay, brand_terms):
    results = []
    googleplay_import_error = None
    if "googleplay" in stores:
        try:
            import google_play_scraper  # noqa: F401
        except ImportError:
            googleplay_import_error = (
                "google-play-scraper is not installed; run: "
                "pip install -r requirements.txt"
            )

    for name in names:
        entry = {"name": name, "stores": {}}
        store_statuses = []
        for store in stores:
            per_country = {}
            for country in countries:
                if store == "googleplay" and googleplay_import_error:
                    per_country[country] = {"status": "error", "error": googleplay_import_error}
                    continue
                try:
                    apps = with_retry(STORES[store], name, country, limit)
                    per_country[country] = judge(name, apps)
                except Exception as exc:  # network, HTTP, parse errors
                    per_country[country] = {"status": "error",
                                            "error": f"{type(exc).__name__}: {exc}"}
                time.sleep(delay)
            store_status = worst([r["status"] for r in per_country.values()])
            entry["stores"][store] = {"status": store_status, "countries": per_country}
            store_statuses.append(store_status)

        # Stores/countries that failed: the verdict says nothing about them,
        # so the caller must check them another way before calling a name clean.
        entry["unchecked_stores"] = [
            f"{store}:{country}"
            for store, data in entry["stores"].items()
            for country, res in data["countries"].items()
            if res["status"] == "error"
        ]
        entry["brand_terms"] = find_brand_terms(name, brand_terms)
        overall = worst(store_statuses)
        if entry["brand_terms"] and overall == "green":
            overall = "yellow"
        entry["overall"] = overall
        results.append(entry)
    return results


# ---------------------------------------------------------------- cli

def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("names", nargs="*", help="candidate names")
    parser.add_argument("--stdin", action="store_true", help="read one name per line from stdin")
    parser.add_argument("--countries", default="us", help="comma-separated country codes (default: us)")
    parser.add_argument("--stores", default="appstore,googleplay",
                        help="comma-separated: appstore,googleplay")
    parser.add_argument("--limit", type=int, default=20, help="search results per store (default: 20)")
    parser.add_argument("--delay", type=float, default=0.5, help="seconds between requests")
    parser.add_argument("--brand-terms", type=Path, default=DEFAULT_BRAND_FILE,
                        help="markdown list of risky brand terms")
    args = parser.parse_args()

    names = list(args.names)
    if args.stdin:
        names += [line.strip() for line in sys.stdin if line.strip()]
    names = list(dict.fromkeys(names))  # dedupe, keep order
    if not names:
        parser.error("no names given")

    stores = [s.strip() for s in args.stores.split(",") if s.strip()]
    unknown = [s for s in stores if s not in STORES]
    if unknown:
        parser.error(f"unknown store(s): {', '.join(unknown)}")
    countries = [c.strip().lower() for c in args.countries.split(",") if c.strip()]

    results = check_names(names, stores, countries, args.limit, args.delay,
                          load_brand_terms(args.brand_terms))
    json.dump({"countries": countries, "stores": stores, "results": results},
              sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 1 if all(r["overall"] == "error" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
