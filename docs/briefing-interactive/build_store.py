#!/usr/bin/env python3
"""Prototype ingest: build items.sqlite3 for the interactive-briefing design test.

Sources (read-only):
  - ~/focu-runtime/daily/digested/2026-12-07.json  (5 selected top-level items)
  - ~/focu-runtime/linkedin/feed.sqlite3          (50 posts, day 2026-12-06 -> sub-items)
  - ~/focu-runtime/superlinear/feed.sqlite3       (10 posts, day 2026-12-06 -> sub-items)
  - ~/focu-runtime/evidence/receipt-2026-12-07.json (provenance)

Content hash = sha256 of canonicalized URL (fragment + tracking params stripped,
twitter.com -> x.com); fallback sha256 of normalized source+title. Matches the
standing dedup rule (2026-10-05).
"""
import hashlib, json, re, sqlite3, sys
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

HERE = Path(__file__).parent
RT = Path.home() / "focu-runtime"
DAY = "2026-12-07"
FEED_DAY = "2026-12-06"  # digest units in today's briefing were collected yesterday

TRACKING = {"utm_source","utm_medium","utm_campaign","utm_term","utm_content",
            "fbclid","gclid","ref","ref_src","mc_cid","mc_eid"}

def canonical_url(u: str) -> str:
    if not u:
        return ""
    p = urlsplit(u.strip())
    host = p.netloc.lower()
    if host in ("twitter.com", "www.twitter.com", "mobile.twitter.com"):
        host = "x.com"
    q = [(k, v) for k, v in parse_qsl(p.query) if k.lower() not in TRACKING]
    return urlunsplit((p.scheme.lower(), host, p.path.rstrip("/") or "/", urlencode(q), ""))

def content_hash(url: str, source: str, title: str) -> str:
    cu = canonical_url(url)
    basis = cu if cu else "src:" + re.sub(r"\s+", " ", (source + "|" + title).strip().lower())
    return hashlib.sha256(basis.encode()).hexdigest()

FIG_RE = re.compile(r"(\$\s?\d[\d,]*(?:\.\d+)?\s?(?:million|billion|trillion|M|B|K)?|\d+(?:\.\d+)?\s?%|\d[\d,]*\s?(?:MW|GW|users|tasks|models))", re.I)
def key_figures(body: str, limit=6):
    seen, out = set(), []
    for m in FIG_RE.finditer(body or ""):
        v = re.sub(r"\s+", " ", m.group(1)).strip()
        if v.lower() not in seen:
            seen.add(v.lower()); out.append(v)
        if len(out) >= limit: break
    return out

def gist_of(body: str, limit=240):
    t = re.sub(r"\s+", " ", body or "").strip()
    return t[:limit]

# --- coarse category rules (prototype only; production uses digest-time tagging) ---
def categorize(source, title, body):
    t = (title + " " + (body or "")[:500]).lower()
    if source == "ThinkGeoEnergy" or "geothermal" in t: return "geothermal"
    if source in ("OpenAI Official", "Anthropic Official"): return "ai-frontier"
    if source == "Superlinear Academy": return "community"
    if source == "LinkedIn Feed":
        if re.search(r"hiring|job|career|recruit", t): return "careers"
        if re.search(r"certified|certification|badge|credential", t): return "credentials"
        if re.search(r"fundrais|donat|charity", t): return "community"
        return "commentary"
    return "general"

SCHEMA = """
CREATE TABLE items (
  item_id        TEXT PRIMARY KEY,
  parent_id      TEXT REFERENCES items(item_id),
  content_hash   TEXT NOT NULL,
  source         TEXT NOT NULL,
  source_id      TEXT,
  title          TEXT NOT NULL,
  gist           TEXT,
  body           TEXT,
  body_ref       TEXT,
  url            TEXT,
  canonical_url  TEXT,
  published_at   TEXT,
  collected_at   TEXT,
  briefing_date  TEXT NOT NULL,
  category       TEXT,
  key_figures    TEXT,           -- JSON list
  origin         TEXT NOT NULL DEFAULT 'registered_daily',
  digest_score   REAL,
  receipt_ref    TEXT,
  UNIQUE(content_hash, briefing_date)
);
CREATE TABLE item_state (
  item_id     TEXT PRIMARY KEY REFERENCES items(item_id),
  state       TEXT NOT NULL DEFAULT 'unseen'
              CHECK(state IN ('unseen','presented','skipped','expanded','followup')),
  presented_at TEXT,
  updated_at   TEXT
);
CREATE TABLE item_events (
  event_id   INTEGER PRIMARY KEY AUTOINCREMENT,
  item_id    TEXT NOT NULL REFERENCES items(item_id),
  session_id TEXT,
  event      TEXT NOT NULL,
  detail     TEXT,
  at         TEXT NOT NULL
);
CREATE INDEX idx_items_day ON items(briefing_date, category);
"""

def main():
    db_path = HERE / "items.sqlite3"
    if db_path.exists(): db_path.unlink()
    db = sqlite3.connect(db_path)
    db.executescript(SCHEMA)
    receipt_ref = f"evidence/receipt-{DAY}.json"
    digested = json.loads((RT / "daily/digested" / f"{DAY}.json").read_text())["research"]

    n_top = n_sub = 0
    parent_by_source = {}
    for it in digested:
        ch = content_hash(it["url"], it["source"], it["title"])
        db.execute(
            """INSERT INTO items (item_id,parent_id,content_hash,source,source_id,title,gist,body,
               body_ref,url,canonical_url,published_at,collected_at,briefing_date,category,
               key_figures,origin,digest_score,receipt_ref)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (it["content_id"], None, ch, it["source"], it.get("source_id"), it["title"],
             gist_of(it["body"]), it["body"], f"few.sqlite3:content_revisions/{it['revision_id']}",
             it["url"], canonical_url(it["url"]), it.get("published_at"), None, DAY,
             categorize(it["source"], it["title"], it["body"]),
             json.dumps(key_figures(it["body"])), "registered_daily", it.get("score"), receipt_ref))
        db.execute("INSERT INTO item_state (item_id) VALUES (?)", (it["content_id"],))
        parent_by_source[it["source"]] = it["content_id"]
        n_top += 1

    # --- sub-items: LinkedIn posts (day FEED_DAY) ---
    li = sqlite3.connect(f"file:{RT}/linkedin/feed.sqlite3?mode=ro", uri=True)
    for url, author, headline, gist, scraped_at in li.execute(
            "SELECT url,author,headline,gist,scraped_at FROM items WHERE day=? ORDER BY scraped_at", (FEED_DAY,)):
        title = (author or "?") + (f" — {headline}" if headline else "")
        ch = content_hash(url, "LinkedIn Feed", title)
        iid = "sub_" + ch[:16]
        db.execute(
            """INSERT OR IGNORE INTO items (item_id,parent_id,content_hash,source,title,gist,body,
               body_ref,url,canonical_url,published_at,collected_at,briefing_date,category,
               key_figures,origin,digest_score,receipt_ref)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (iid, parent_by_source["LinkedIn Feed"], ch, "LinkedIn Feed", title, gist, gist,
             "linkedin/feed.sqlite3:items", url, canonical_url(url), None, scraped_at, DAY,
             categorize("LinkedIn Feed", title, gist), json.dumps(key_figures(gist or "")),
             "registered_daily", None, receipt_ref))
        if db.execute("SELECT changes()").fetchone()[0]:
            db.execute("INSERT INTO item_state (item_id) VALUES (?)", (iid,)); n_sub += 1
    li.close()

    # --- sub-items: Superlinear posts (day FEED_DAY) ---
    sl = sqlite3.connect(f"file:{RT}/superlinear/feed.sqlite3?mode=ro", uri=True)
    for url, author, headline, gist, collected_at in sl.execute(
            "SELECT url,author,headline,gist,collected_at FROM items WHERE day=? ORDER BY collected_at", (FEED_DAY,)):
        title = (author or "?") + (f" — {headline}" if headline else "")
        ch = content_hash(url, "Superlinear Academy", title)
        iid = "sub_" + ch[:16]
        db.execute(
            """INSERT OR IGNORE INTO items (item_id,parent_id,content_hash,source,title,gist,body,
               body_ref,url,canonical_url,published_at,collected_at,briefing_date,category,
               key_figures,origin,digest_score,receipt_ref)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (iid, parent_by_source["Superlinear Academy"], ch, "Superlinear Academy", title, gist, gist,
             "superlinear/feed.sqlite3:items", url, canonical_url(url), None, collected_at, DAY,
             categorize("Superlinear Academy", title, gist), json.dumps(key_figures(gist or "")),
             "registered_daily", None, receipt_ref))
        if db.execute("SELECT changes()").fetchone()[0]:
            db.execute("INSERT INTO item_state (item_id) VALUES (?)", (iid,)); n_sub += 1
    sl.close()

    db.commit()
    total = db.execute("SELECT count(*) FROM items").fetchone()[0]
    print(f"ingested: top={n_top} sub={n_sub} total_rows={total} -> {db_path}")
    for row in db.execute("SELECT category, count(*) FROM items GROUP BY category ORDER BY 2 DESC"):
        print("  category:", row[0], row[1])
    db.close()

if __name__ == "__main__":
    main()
