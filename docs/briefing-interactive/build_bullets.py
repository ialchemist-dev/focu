#!/usr/bin/env python3
"""Prototype bullet-layer builder for the interactive-briefing design (v2).

Reads items.sqlite3 (built by build_store.py) and generates the PRE-COMPUTED
bullet layer Jerry specified on 2026-12-07: condensed bullet points, written
into the store BEFORE any interaction, each graph-linked to the item(s) it
summarises (bullet_items). Bullet text is derived only from stored
title/gist/body — tally bullets link by stored category so their counts are
true by construction; the script asserts every count it states.

Levels:
  agenda          — first-contact pass (one bullet per substantive main +
                    one overview bullet per digest unit)
  digest-category — second layer inside a digest unit: the new-technology
                    group header + tally bullets for low-signal categories
  item            — individual breakouts: new-tech discussions inside
                    LinkedIn; per-post bullets inside Superlinear

Idempotent: bullets for the day are deleted and rebuilt (bullets are derived
data, never hand-edited).
"""
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
DAY = "2026-12-07"
GEN = "build_bullets.py (curated rules, v2 prototype)"

# New-technology discussions inside LinkedIn, identified from stored gists:
# posts whose gist describes a technology, model, system, or empirical
# technical finding (not opinions, hiring, or badges). Order = emphasis.
NEWTECH = [
    ("b_li_telura", 2,
     "Telura (Germany) is developing electric-pulse drilling for next-generation geothermal — $5M backing, advancing toward field testing. (via SPE)"),
    ("b_li_basir", 3,
     "Project BASIR: Halliburton–Aramco delivered an industry-first slimhole look-ahead formation evaluation system."),
    ("b_li_ergo", 4,
     "Amazon introduced Ergo, its first internally developed open-weight model — 1.1T parameters, built for long-horizon agentic tasks, weights downloadable."),
    ("b_li_greenlight", 5,
     "AWS Greenlight (re:Invent 2026) compiles plain-English company policies into formal math and proves compliance before execution — aimed at enterprise AI agents stuck in pilot mode."),
    ("b_li_nemotron", 6,
     "NVIDIA gave a first look at Nemotron Decision Models at GTC D.C., coming later this month."),
    ("b_li_harness", 7,
     "Harness effect: on a neutral harness Gemini 4 Neon and GPT-6.2 Sol scored almost the same; inside their own tools Gemini jumped to 39% while GPT-6.2 Sol fell to 8.3%."),
    ("b_li_localrag", 8,
     "Local-RAG finding: how new the material is to the model matters more than question difficulty — a local LLM answered 0 of 15 new-paper questions despite having the passages."),
    ("b_li_ragseries", 9,
     "A daily advent series on building enterprise RAG pipelines: parsing, retrieval, validated generation, controlled agents."),
]
NEWTECH_IDS = {
    "b_li_telura": "sub_5e38ff4754591229",
    "b_li_basir": "sub_4a12657427826834",
    "b_li_ergo": "sub_59b050f89650ec5a",
    "b_li_greenlight": "sub_d80f1e97f046282b",
    "b_li_nemotron": "sub_a7a497b5ec8b600e",
    "b_li_harness": "sub_458879fa578f220b",
    "b_li_localrag": "sub_b405b0f26672124a",
    "b_li_ragseries": "sub_1c84c191470d0107",
}

# Superlinear clusters (digest-category bullets) and per-post item bullets.
SL_CLUSTERS = [
    ("b_sl_build", 1,
     "Hands-on build reports (4 posts): a civil engineer shipped ADA curb-ramp designs with Claude Code — and found the workflow is not fully automatic; a literature-search workflow for researchers that lands a readable report in Obsidian every morning at 08:30; a Singapore fintech risk veteran (fraud/credit, 10+ years) building long-running automated work systems with AI agents; a real star-map explorer built with Claude that silently died five months after launch.",
     ["sub_602bbd7b4aff5078", "sub_2bff7e8b0e698e2e", "sub_e780bb22384a4f63", "sub_dd8839b9eaa5ee1b"]),
    ("b_sl_essays", 2,
     "AI adoption & writing (3 posts): why enterprises buy AI seats nobody ends up using — AI's way of creating value clashes with how the organisation runs; a new self-media creator on why AI can write viral posts but not your story; some Japanese learners study AI from paper books — three common types of AI books and their prices.",
     ["sub_729837b6af29116d", "sub_4e1bdf7eef490676", "sub_0bb8aa3a24f8712f"]),
    ("b_sl_hiring", 3,
     "Hiring (2 posts): Senior Director ML/AI to lead a global AI team, Bay Area or London, $700–900K base; AI Infra solutions architect, Shanghai.",
     ["sub_599a3c1109a167a1", "sub_b5868f2594f18394"]),
    ("b_sl_intro", 4,
     "Community (1 post): a new member from Shenzhen, five years in internet fortune-telling / emotional-support work, wants to build something real with AI.",
     ["sub_92a3bd81660394ee"]),
]
SL_POSTS = [
    ("b_sl_p_ub", 11, "UB, a licensed civil engineer at a US firm, spent two weeks producing ADA curb-ramp designs for three intersections with Claude Code — and argues the 'fully automatic' workflow is not fully automatic.", "sub_602bbd7b4aff5078"),
    ("b_sl_p_vivi", 12, "Vivi built a literature-search and research-opportunity workflow for researchers (from an AI Architecture course exercise); it generates a readable report in Obsidian automatically at 08:30 daily.", "sub_2bff7e8b0e698e2e"),
    ("b_sl_p_johnchan", 13, "John Chan, 10+ years in Singapore fintech risk (fraud, credit), is exploring B2B side projects and researching long-running automated work systems built on AI agents.", "sub_e780bb22384a4f63"),
    ("b_sl_p_ambrosia", 14, "Ambrosia Zheng built a draggable, zoomable real star-map explorer with Claude; five months after launch she discovered the site had quietly gone down.", "sub_dd8839b9eaa5ee1b"),
    ("b_sl_p_yuank", 15, "yuan k: companies bought AI seats and ran training, yet active users stay a minority months later — what is stuck is the mismatch between how AI creates value and how the organisation operates.", "sub_729837b6af29116d"),
    ("b_sl_p_cuihua", 16, "脆花 is starting self-media and thinking through what to make; citing Dan Koe's three kinds of creators — influencers, personal brands, craftsmen — AI can write a viral post, but not your story.", "sub_4e1bdf7eef490676"),
    ("b_sl_p_zackery", 17, "Zackery: some people in Japan learn AI from paper books; from his research stay there he catalogues three common types of Japanese AI books and their prices.", "sub_0bb8aa3a24f8712f"),
    ("b_sl_p_li", 18, "Li is hiring a Senior Director ML/AI to lead a global AI team — North America Bay Area or London, base salary $700–900K.", "sub_599a3c1109a167a1"),
    ("b_sl_p_starzhang", 19, "Star Zhang is urgently hiring an AI Infra solutions architect based in Shanghai — architecture design, delivery, client-facing work; client experience required.", "sub_b5868f2594f18394"),
    ("b_sl_p_tomt", 20, "tom.T, new member from Shenzhen: nearly five years in internet fortune-telling / emotional-support work, previously product operations; hopes to build something real with AI.", "sub_92a3bd81660394ee"),
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS bullets (
  bullet_id      TEXT PRIMARY KEY,
  briefing_date  TEXT NOT NULL,
  level          TEXT NOT NULL CHECK(level IN ('agenda','digest-category','item')),
  parent_item_id TEXT REFERENCES items(item_id),
  text           TEXT NOT NULL,
  emphasis_rank  INTEGER NOT NULL,
  generated_at   TEXT NOT NULL,
  generator      TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS bullet_items (
  bullet_id TEXT NOT NULL REFERENCES bullets(bullet_id),
  item_id   TEXT NOT NULL REFERENCES items(item_id),
  PRIMARY KEY (bullet_id, item_id)
);
CREATE INDEX IF NOT EXISTS idx_bullets_day ON bullets(briefing_date, level, emphasis_rank);
"""


def main():
    db = sqlite3.connect(HERE / "items.sqlite3")
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")

    top = {r["source"]: r["item_id"] for r in db.execute(
        "SELECT item_id, source FROM items WHERE briefing_date=? AND parent_id IS NULL", (DAY,))}
    li_id, sl_id = top["LinkedIn Feed"], top["Superlinear Academy"]

    def children(parent, category=None):
        q = "SELECT item_id FROM items WHERE parent_id=?"
        args = [parent]
        if category:
            q += " AND category=?"
            args.append(category)
        return [r["item_id"] for r in db.execute(q, args)]

    li_all = children(li_id)
    li_careers = children(li_id, "careers")
    li_creds = children(li_id, "credentials")
    li_community = children(li_id, "community")
    newtech_ids = [NEWTECH_IDS[b] for b, _, _ in NEWTECH]
    li_commentary_rest = [i for i in children(li_id, "commentary") if i not in set(newtech_ids)]
    assert len(li_all) == 50 and len(li_careers) == 6 and len(li_creds) == 12
    assert len(li_commentary_rest) == 22 and len(li_community) == 2 and len(newtech_ids) == 8
    for iid in newtech_ids + [i for _, _, _, ids in SL_CLUSTERS for i in ids] + [i for *_, i in SL_POSTS]:
        assert db.execute("SELECT 1 FROM items WHERE item_id=?", (iid,)).fetchone(), iid

    bullets = []  # (bullet_id, level, parent_item_id, text, rank, [item_ids])

    # --- agenda level ---
    bullets.append(("b_a_terrawave", "agenda", None,
        "TerraWave Energy emerged from stealth with a $22M raise to fund laser drilling technology for geothermal.",
        1, [top["ThinkGeoEnergy"]]))
    bullets.append(("b_a_anthropic", "agenda", None,
        "Anthropic looks back on the 2026 midterms: more people used Claude during them than in any previous US election — about 10% of US Claude.ai conversations on Election Day touched politics.",
        2, [top["Anthropic Official"]]))
    bullets.append(("b_a_openai", "agenda", None,
        "OpenAI and AWS expanded their partnership at re:Invent — Cyber models on Amazon Bedrock and credits to help enterprises put AI into production and strengthen cyber defenses.",
        3, [top["OpenAI Official"]]))
    bullets.append(("b_a_linkedin", "agenda", None,
        "LinkedIn, 50 posts: the new-technology discussions lead — electric-pulse drilling, a new 1.1T open-weight model, RAG findings; hiring (6) and certificates (12) are tallied, not listed.",
        4, [li_id]))
    bullets.append(("b_a_superlinear", "agenda", None,
        "Superlinear Academy, 10 posts: hands-on agent build reports, two senior AI hiring posts, and community notes — clustered below, one line per post on drill-in.",
        5, [sl_id]))

    # --- LinkedIn: new-tech group header + individual breakouts + tallies ---
    bullets.append(("b_li_newtech", "digest-category", li_id,
        "New-technology discussions (8 of the 50) — each broken out individually below; everything else in LinkedIn is tallied.",
        1, newtech_ids))
    for bid, rank, text in NEWTECH:
        bullets.append((bid, "item", li_id, text, rank, [NEWTECH_IDS[bid]]))
    bullets.append(("b_li_commentary", "digest-category", li_id,
        f"Other commentary ({len(li_commentary_rest)} posts, tallied): industry opinions, personal reflections, and several IBM/AWS certificate shares.",
        10, li_commentary_rest))
    bullets.append(("b_li_careers", "digest-category", li_id,
        "Careers (6 posts, tallied): ExxonMobil hiring in Kuala Lumpur and for its Houston imaging team; Los Alamos hiring nuclear facilities engineers; a drilling-engineering team build in Gelsenkirchen; 30 AI research companies hiring.",
        11, li_careers))
    bullets.append(("b_li_credentials", "digest-category", li_id,
        "Certificates & badges (12 posts, tallied): AWS and IBM certifications and course completions.",
        12, li_creds))
    bullets.append(("b_li_community", "digest-category", li_id,
        "Community (2 posts, tallied): a fundraiser for the family of a Brooklyn subway-attack victim; an IBM achievement share.",
        13, li_community))

    # --- Superlinear: cluster bullets + per-post bullets ---
    for bid, rank, text, ids in SL_CLUSTERS:
        bullets.append((bid, "digest-category", sl_id, text, rank, ids))
    for bid, rank, text, iid in SL_POSTS:
        bullets.append((bid, "item", sl_id, text, rank, [iid]))

    db.execute("DELETE FROM bullet_items WHERE bullet_id IN (SELECT bullet_id FROM bullets WHERE briefing_date=?)", (DAY,))
    db.execute("DELETE FROM bullets WHERE briefing_date=?", (DAY,))
    for bid, level, parent, text, rank, ids in bullets:
        db.execute("INSERT INTO bullets VALUES (?,?,?,?,?,?,?,?)",
                   (bid, DAY, level, parent, text, rank, now, GEN))
        db.executemany("INSERT INTO bullet_items VALUES (?,?)", [(bid, i) for i in ids])
    db.commit()

    for lvl in ("agenda", "digest-category", "item"):
        n = db.execute("SELECT count(*) FROM bullets WHERE briefing_date=? AND level=?", (DAY, lvl)).fetchone()[0]
        print(f"  level {lvl}: {n} bullets")
    links = db.execute("SELECT count(*) FROM bullet_items").fetchone()[0]
    print(f"bullets total: {len(bullets)}, bullet->item links: {links}")
    db.close()


if __name__ == "__main__":
    main()
