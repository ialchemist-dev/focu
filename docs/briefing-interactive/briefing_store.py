#!/usr/bin/env python3
"""Prototype query CLI for the interactive-briefing item store.

Usage:
  briefing_store.py agenda [--day YYYY-MM-DD]        # session opening: counts by category + top items
  briefing_store.py list [--day D] [--category C] [--state S]
  briefing_store.py show <item_id>                   # full body (expansion source)
  briefing_store.py mark <item_id> <state> [--session S] [--detail TEXT]
  briefing_store.py events <item_id>                 # interaction audit trail
  briefing_store.py bullets [--day D] [--level L] [--parent ITEM_ID]
                                                     # pre-computed bullet layer (v2)
  briefing_store.py trace <bullet_id>                # bullet -> items -> body_ref + URL
States: unseen presented skipped expanded followup
"""
import argparse, json, sqlite3, sys
from datetime import datetime, timezone
from pathlib import Path

DB = Path(__file__).parent / "items.sqlite3"

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("agenda", "list"):
        p = sub.add_parser(name); p.add_argument("--day", default="2026-12-07")
        if name == "list":
            p.add_argument("--category"); p.add_argument("--state")
    p = sub.add_parser("show"); p.add_argument("item_id")
    p = sub.add_parser("mark"); p.add_argument("item_id"); p.add_argument("state")
    p.add_argument("--session", default="proto-session-1"); p.add_argument("--detail", default="")
    p = sub.add_parser("events"); p.add_argument("item_id")
    p = sub.add_parser("bullets"); p.add_argument("--day", default="2026-12-07")
    p.add_argument("--level"); p.add_argument("--parent")
    p = sub.add_parser("trace"); p.add_argument("bullet_id")
    a = ap.parse_args()

    db = sqlite3.connect(DB); db.row_factory = sqlite3.Row

    if a.cmd == "agenda":
        rows = db.execute(
            """SELECT i.category, count(*) n, sum(s.state='unseen') unseen
               FROM items i JOIN item_state s USING(item_id)
               WHERE i.briefing_date=? AND i.parent_id IS NULL OR i.briefing_date=? AND i.category IS NOT NULL
               GROUP BY i.category ORDER BY n DESC""", (a.day, a.day)).fetchall()
        total = db.execute("SELECT count(*) FROM items WHERE briefing_date=?", (a.day,)).fetchone()[0]
        print(f"AGENDA {a.day}: {total} items in store")
        for r in rows: print(f"  {r['category']:<14} {r['n']:>3} items ({r['unseen']} unseen)")
        print("Top-level items (presentation order = digest score desc):")
        for r in db.execute(
            """SELECT i.item_id, i.source, i.title, s.state FROM items i JOIN item_state s USING(item_id)
               WHERE i.briefing_date=? AND i.parent_id IS NULL ORDER BY i.digest_score DESC""", (a.day,)):
            print(f"  [{r['state']:<9}] {r['source']:<20} {r['title'][:80]}  ({r['item_id'][:20]}...)")

    elif a.cmd == "list":
        q = "SELECT i.item_id,i.source,i.title,i.category,s.state FROM items i JOIN item_state s USING(item_id) WHERE i.briefing_date=?"
        args = [a.day]
        if a.category: q += " AND i.category=?"; args.append(a.category)
        if a.state: q += " AND s.state=?"; args.append(a.state)
        q += " ORDER BY i.source, i.title"
        rows = db.execute(q, args).fetchall()
        print(f"{len(rows)} items")
        for r in rows: print(f"  [{r['state']:<9}] {r['category']:<12} {r['source']:<20} {r['title'][:70]}")

    elif a.cmd == "show":
        r = db.execute("SELECT * FROM items WHERE item_id=?", (a.item_id,)).fetchone()
        if not r: sys.exit(f"no such item: {a.item_id}")
        print(f"TITLE: {r['title']}\nSOURCE: {r['source']}  URL: {r['url']}\n"
              f"PUBLISHED: {r['published_at']}  COLLECTED: {r['collected_at']}  CATEGORY: {r['category']}\n"
              f"KEY FIGURES: {r['key_figures']}\nBODY_REF: {r['body_ref']}  RECEIPT: {r['receipt_ref']}\n--- BODY ---\n{r['body']}")

    elif a.cmd == "mark":
        cur = db.execute("SELECT state FROM item_state WHERE item_id=?", (a.item_id,)).fetchone()
        if not cur: sys.exit(f"no such item: {a.item_id}")
        db.execute("UPDATE item_state SET state=?, presented_at=COALESCE(presented_at,?), updated_at=? WHERE item_id=?",
                   (a.state, now(), now(), a.item_id))
        db.execute("INSERT INTO item_events (item_id,session_id,event,detail,at) VALUES (?,?,?,?,?)",
                   (a.item_id, a.session, f"{cur['state']}->{a.state}", a.detail, now()))
        db.commit()
        print(f"{a.item_id}: {cur['state']} -> {a.state}")

    elif a.cmd == "bullets":
        q = """SELECT b.bullet_id, b.level, b.emphasis_rank, b.text, count(bi.item_id) n_items
               FROM bullets b LEFT JOIN bullet_items bi USING(bullet_id) WHERE b.briefing_date=?"""
        args = [a.day]
        if a.level: q += " AND b.level=?"; args.append(a.level)
        if a.parent: q += " AND b.parent_item_id=?"; args.append(a.parent)
        q += " GROUP BY b.bullet_id ORDER BY b.level, b.emphasis_rank"
        rows = db.execute(q, args).fetchall()
        print(f"{len(rows)} bullets")
        for r in rows:
            print(f"  [{r['level']:<15} #{r['emphasis_rank']:<2}] ({r['n_items']} items) {r['text']}")

    elif a.cmd == "trace":
        b = db.execute("SELECT * FROM bullets WHERE bullet_id=?", (a.bullet_id,)).fetchone()
        if not b: sys.exit(f"no such bullet: {a.bullet_id}")
        print(f"BULLET {b['bullet_id']} [{b['level']} #{b['emphasis_rank']}] {b['text']}")
        for r in db.execute(
            """SELECT i.item_id, i.source, i.title, i.body_ref, i.url, i.receipt_ref
               FROM bullet_items bi JOIN items i USING(item_id) WHERE bi.bullet_id=?""", (a.bullet_id,)):
            print(f"  -> ITEM {r['item_id']}\n     {r['source']}: {r['title'][:90]}\n"
                  f"     BODY_REF: {r['body_ref']}\n     URL: {r['url']}\n     RECEIPT: {r['receipt_ref']}")

    elif a.cmd == "events":
        for r in db.execute("SELECT at,session_id,event,detail FROM item_events WHERE item_id=? ORDER BY event_id", (a.item_id,)):
            print(f"  {r['at']}  [{r['session_id']}] {r['event']}  {r['detail']}")
    db.close()

if __name__ == "__main__":
    main()
