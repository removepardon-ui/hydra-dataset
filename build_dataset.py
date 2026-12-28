"""
Build a searchable dataset from Hydra JSON source links.

Reads a list of URLs from a markdown/text file, fetches each JSON,
normalizes the entries into a common schema, and saves the result
to JSON, CSV, and SQLite formats for searching.

Usage:
    python build_dataset.py
"""

from __future__ import annotations

import concurrent.futures
import csv
import json
import re
import sqlite3
from pathlib import Path
from typing import Any

import requests

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

SOURCE_FILE = Path("C:/Users/john/Downloads/Untitled-1.md")
OUTPUT_DIR = Path(__file__).resolve().parent / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

COMBINED_JSON = OUTPUT_DIR / "all_games.json"
CSV_FILE = OUTPUT_DIR / "all_games.csv"
SQLITE_DB = OUTPUT_DIR / "all_games.db"

REQUEST_TIMEOUT = 30  # seconds
MAX_WORKERS = 8  # parallel downloads


def extract_urls(markdown_path: Path) -> list[str]:
    """Extract http(s) URLs from a markdown/text file, one per line."""
    urls: list[str] = []
    url_pattern = re.compile(r"https?://[^\s\)]+")
    with markdown_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            match = url_pattern.search(line)
            if match:
                url = match.group(0).rstrip("),.")
                urls.append(url)
    return urls


def fetch_json(url: str) -> dict[str, Any] | None:
    """Fetch a single JSON URL and return the parsed dict, or None on failure."""
    try:
        resp = requests.get(url, timeout=REQUEST_TIMEOUT, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
        return resp.json()
    except Exception as exc:  # noqa: BLE001
        print(f"  [ERROR] {url}: {exc}")
        return None


def normalize_entry(source_name: str, entry: dict[str, Any]) -> dict[str, Any]:
    """Normalize a single download entry into a common schema."""
    return {
        "source": source_name,
        "title": entry.get("title", ""),
        "uris": entry.get("uris", []),
        "primary_uri": entry.get("uris", [None])[0] if entry.get("uris") else None,
        "upload_date": entry.get("uploadDate", ""),
        "file_size": entry.get("fileSize", ""),
    }


def process_url(url: str) -> list[dict[str, Any]]:
    """Download and normalize one source URL. Returns list of normalized entries."""
    data = fetch_json(url)
    if data is None:
        return []

    source_name = data.get("name", url)
    downloads = data.get("downloads", [])

    if not isinstance(downloads, list):
        print(f"  [WARN] {url}: 'downloads' is not a list, skipping")
        return []

    entries = [normalize_entry(source_name, e) for e in downloads if isinstance(e, dict)]
    print(f"  [OK] {url}: {len(entries)} entries from '{source_name}'")
    return entries


def build_dataset() -> None:
    urls = extract_urls(SOURCE_FILE)
    print(f"Found {len(urls)} URLs in {SOURCE_FILE}\n")

    all_entries: list[dict[str, Any]] = []

    # Fetch in parallel
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        future_to_url = {executor.submit(process_url, u): u for u in urls}
        for future in concurrent.futures.as_completed(future_to_url):
            entries = future.result()
            all_entries.extend(entries)

    print(f"\nTotal entries collected: {len(all_entries)}")

    if not all_entries:
        print("No entries collected. Exiting.")
        return

    # Deduplicate by (source, title, primary_uri)
    seen: set[tuple[str, str, str | None]] = set()
    unique_entries: list[dict[str, Any]] = []
    for e in all_entries:
        key = (e["source"], e["title"], e["primary_uri"])
        if key not in seen:
            seen.add(key)
            unique_entries.append(e)

    print(f"Unique entries after dedup: {len(unique_entries)}")

    # Sort by source then title for readability
    unique_entries.sort(key=lambda x: (x["source"].lower(), x["title"].lower()))

    # ---------- Write combined JSON ----------
    with COMBINED_JSON.open("w", encoding="utf-8") as f:
        json.dump(unique_entries, f, indent=2, ensure_ascii=False)
    print(f"Wrote {COMBINED_JSON}")

    # ---------- Write CSV ----------
    fieldnames = ["source", "title", "primary_uri", "uris", "upload_date", "file_size"]
    with CSV_FILE.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for e in unique_entries:
            row = dict(e)
            row["uris"] = " || ".join(e["uris"])  # flatten array for CSV
            writer.writerow(row)
    print(f"Wrote {CSV_FILE}")

    # ---------- Write SQLite ----------
    if SQLITE_DB.exists():
        SQLITE_DB.unlink()
    conn = sqlite3.connect(SQLITE_DB)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE games (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,
            title TEXT NOT NULL,
            primary_uri TEXT,
            uris TEXT,
            upload_date TEXT,
            file_size TEXT
        )
        """
    )
    cur.execute("CREATE INDEX idx_games_title ON games(title)")
    cur.execute("CREATE INDEX idx_games_source ON games(source)")
    cur.execute("CREATE INDEX idx_games_source_title ON games(source, title)")

    for e in unique_entries:
        cur.execute(
            """
            INSERT INTO games (source, title, primary_uri, uris, upload_date, file_size)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                e["source"],
                e["title"],
                e["primary_uri"],
                " || ".join(e["uris"]),
                e["upload_date"],
                e["file_size"],
            ),
        )
    conn.commit()
    conn.close()
    print(f"Wrote {SQLITE_DB}")

    print("\nDone! You can now search the dataset using the search script.")


def search_dataset(
    query: str, db_path: Path = SQLITE_DB, limit: int = 20
) -> list[dict[str, Any]]:
    """Search the SQLite database by title (case-insensitive, LIKE)."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    like_pattern = f"%{query}%"
    cur.execute(
        """
        SELECT source, title, primary_uri, uris, upload_date, file_size
        FROM games
        WHERE title LIKE ?
        ORDER BY source, title
        LIMIT ?
        """,
        (like_pattern, limit),
    )
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


if __name__ == "__main__":
    build_dataset()