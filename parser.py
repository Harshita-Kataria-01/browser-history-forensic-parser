"""Browser History Forensic Parser (Chrome / Edge)
Put this file in the same folder as a COPY of the 'History' file, then run it.
"""
import csv
import hashlib
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
DB = FOLDER / "History"
OUT = FOLDER / "output"
IST = timezone(timedelta(hours=5, minutes=30))


def sha256(path):
    """Fingerprint of the file. Same value = file not changed."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def to_ist(chrome_time):
    """Chrome stores time as microseconds since 1 Jan 1601 (UTC)."""
    if not chrome_time:
        return ""
    utc = datetime(1601, 1, 1, tzinfo=timezone.utc) + timedelta(microseconds=chrome_time)
    return utc.astimezone(IST).strftime("%Y-%m-%d %H:%M:%S")


def save_csv(name, header, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def main():
    if not DB.exists():
        print("ERROR: no file named 'History' found in", FOLDER)
        return
    OUT.mkdir(exist_ok=True)
    before = sha256(DB)

    conn = sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)  # read-only

    # 1. Every visit to every page
    visits = [(to_ist(t), url, title) for t, url, title in conn.execute(
        "SELECT v.visit_time, u.url, u.title FROM visits v "
        "JOIN urls u ON u.id = v.url ORDER BY v.visit_time")]

    # 2. What was typed into the search engine
    searches = [(to_ist(t), term) for t, term in conn.execute(
        "SELECT u.last_visit_time, k.term FROM keyword_search_terms k "
        "JOIN urls u ON u.id = k.url_id ORDER BY u.last_visit_time")]

    # 3. Downloads (the last link in the chain is the real source)
    downloads = [(to_ist(t), path, size, url) for t, path, size, url in conn.execute(
        "SELECT d.start_time, d.target_path, d.total_bytes, "
        "(SELECT c.url FROM downloads_url_chains c WHERE c.id = d.id "
        " ORDER BY c.chain_index DESC LIMIT 1) "
        "FROM downloads d ORDER BY d.start_time")]
    conn.close()

    save_csv("visits.csv", ["time_ist", "url", "title"], visits)
    save_csv("searches.csv", ["page_last_visit_ist", "search_term"], searches)
    save_csv("downloads.csv", ["time_ist", "saved_to", "size_bytes", "source_url"], downloads)

    after = sha256(DB)
    summary = (
        "BROWSER HISTORY ANALYSIS SUMMARY\n"
        f"SHA-256 before : {before}\n"
        f"SHA-256 after  : {after}\n"
        f"File unchanged : {before == after}\n"
        f"Visits         : {len(visits)}\n"
        f"Search entries : {len(searches)}\n"
        f"Downloads      : {len(downloads)}\n"
    )
    (OUT / "summary.txt").write_text(summary, encoding="utf-8")
    print(summary)
    print("Results saved in:", OUT)


try:
    main()
except Exception as error:
    print("ERROR:", error)
input("\nPress Enter to close...")
