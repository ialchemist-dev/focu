# Daily Briefing as Two Systems — Design (2026-12-07)

Status: **MAIN FRAMEWORK — promoted 2026-12-08.** This design is the main
framework of the Focu system; see [`docs/FRAMEWORK.md`](../FRAMEWORK.md) for
the framework designation, the validating practice of 2026-12-08 (§8 below),
and the open decisions (§9 below). Originally: DESIGN + PROTOTYPE, approved
by Jerry on 2026-12-07 after three live voice tests and synced to the
`ialchemist-dev/focu` repo at his order the same day. Production pipeline,
the `focu-daily-briefing` cron, and the live reader remain unchanged until
he orders implementation. Commissioned by Jerry, voice call 2026-12-07.

Core move: the briefing stops being a rendered product (fixed article + fixed MP3) and
becomes **(1) a fixed-schema item store** plus **(2) an interaction skill** that presents
items conversationally. The article and podcast become *optional renderings* of the same
store, generated on demand, no longer the primary delivery.

Grounding — what exists today (inspected 2026-12-07):

| Existing piece | Shape | Role in this design |
|---|---|---|
| `~/focu-runtime/daily/few.sqlite3` | `sources / contents / content_revisions / observations / episodes / episode_items …` — content already stored with revisions, body hashes, provenance | The item store extends this DB rather than replacing it |
| `evidence/units-<date>.json` | flat list `{source, title, url, published_at, body}` per collected unit | Collector output; ingest boundary unchanged |
| `daily/digested/<date>.json` | `{research: [ {id=content_id, revision_id, source_id, source, title, body, url, published_at, kind, score, gate_priority} ]}` — the frozen daily selection | Feed for the presentation layer (selection + score already computed) |
| `linkedin/feed.sqlite3`, `superlinear/feed.sqlite3` | `items(url PK, author, headline, gist, scraped_at/collected_at, day, session_id)` | Per-post stores; posts become first-class sub-items instead of being flattened into one digest-unit body |
| `evidence/receipt-<date>.json` | per-source candidates/included/failures for the collect window | Provenance anchor: every item traces to a receipt |

---

## 1. Item database

### 1.1 Storage decision

**SQLite, as new tables inside the existing `~/focu-runtime/daily/few.sqlite3`** (prototype
uses a standalone `items.sqlite3` in this folder; production merges the schema in).

Reasoning: (a) the whole stack is already SQLite — `few.sqlite3`, both feed stores; one more
file/database adds no new operational surface; (b) the workload is single-writer (morning
ingest), single-reader (interactive session), ~65 items/day → ~24k rows/year, far inside
SQLite's envelope; (c) the interaction layer needs transactional state updates (mark
presented/skipped mid-conversation) with an append-only audit log — trivial in SQL, awkward
in JSON files; (d) content already lives in `contents/content_revisions`, so items can
reference bodies instead of duplicating them.

### 1.2 Schema

```sql
-- One row per presentable unit. A digest unit (LinkedIn day, Superlinear day) is an item
-- with children: parent_id links each post to its digest unit, so presentation can drill
-- from the unit into individual posts and skip/expand at either granularity.
CREATE TABLE items (
  item_id        TEXT PRIMARY KEY,   -- production: the existing content_id (cnt_…);
                                     -- sub-items: 'sub_' || substr(content_hash,1,16)
  parent_id      TEXT REFERENCES items(item_id),   -- NULL = top-level
  content_hash   TEXT NOT NULL,      -- sha256(canonical_url) else sha256(norm(source|title))
  source         TEXT NOT NULL,      -- display name, matches sources.yaml `name`
  source_id      TEXT,               -- few.sqlite3 sources.source_id
  title          TEXT NOT NULL,
  gist           TEXT,               -- ≤ ~240 chars; what the secretary says first
  body_ref       TEXT NOT NULL,      -- pointer, not a copy: 'few:content_revisions/<rev_id>'
                                     -- or 'linkedin:items/<url>' / 'superlinear:items/<url>'
  url            TEXT,               -- original URL as collected
  canonical_url  TEXT,               -- fragment + tracking params stripped, twitter.com→x.com
  published_at   TEXT,               -- ISO 8601, source-reported
  collected_at   TEXT,               -- ISO 8601, when our collector stored it
  briefing_date  TEXT NOT NULL,      -- Denver date of the briefing this item belongs to
  category       TEXT NOT NULL,      -- taxonomy in §1.4
  key_figures    TEXT,               -- JSON list [{value, basis}] — figures w/ measurement basis
  origin         TEXT NOT NULL       -- 'registered_daily' | 'user_initiated'
                 CHECK(origin IN ('registered_daily','user_initiated')),
  digest_score   REAL,               -- selection score from digest (presentation order)
  receipt_ref    TEXT NOT NULL,      -- 'evidence/receipt-<date>.json' (+ source key inside it)
  UNIQUE(content_hash, briefing_date)
);

-- Current presentation state per item (one row per item). follow-up is NOT a state here:
-- an item can be expanded AND have follow-ups; dispatch lives in `followups`.
CREATE TABLE item_state (
  item_id      TEXT PRIMARY KEY REFERENCES items(item_id),
  state        TEXT NOT NULL DEFAULT 'unseen'
               CHECK(state IN ('unseen','presented','skipped','expanded')),
  presented_at TEXT,                 -- first time the secretary presented it
  updated_at   TEXT
);

-- Append-only audit: every transition, with the session that caused it.
CREATE TABLE item_events (
  event_id   INTEGER PRIMARY KEY AUTOINCREMENT,
  item_id    TEXT NOT NULL REFERENCES items(item_id),
  session_id TEXT NOT NULL,
  event      TEXT NOT NULL,          -- 'presented'|'skipped'|'expanded'|'followup_dispatched'|'revisited'
  detail     TEXT,                   -- e.g. Jerry's cue, or the follow-up's intent id
  at         TEXT NOT NULL
);

CREATE TABLE sessions (
  session_id   TEXT PRIMARY KEY,
  started_at   TEXT NOT NULL,
  ended_at     TEXT,
  briefing_date TEXT NOT NULL,
  presented    INTEGER DEFAULT 0,    -- counters filled at close
  skipped      INTEGER DEFAULT 0,
  expanded     INTEGER DEFAULT 0,
  followups    INTEGER DEFAULT 0
);

-- A follow-up dispatched from an item (research commission, reminder, deeper fetch…).
-- This row is the traceability link: work product → originating item.
CREATE TABLE followups (
  followup_id  TEXT PRIMARY KEY,     -- focu intent id (int_…) when research; else local id
  item_id      TEXT NOT NULL REFERENCES items(item_id),
  kind         TEXT NOT NULL,        -- 'research' | 'reminder' | 'fetch_more' | 'other'
  request_text TEXT NOT NULL,        -- Jerry's words, verbatim where possible
  status       TEXT NOT NULL DEFAULT 'captured',  -- captured|running|delivered|failed
  result_ref   TEXT,                 -- reader item id / file path once delivered
  created_at   TEXT NOT NULL
);
```

Field notes:

- **Bodies are referenced, not copied.** Top-level bodies already exist as
  `content_revisions.body` keyed by `revision_id`; feed posts as rows in the two feed
  stores. `body_ref` resolves to exactly one of those. (The prototype copies bodies into
  its standalone DB only to be self-contained; production should not.)
- **Timestamps are all ISO 8601 with offset.** `published_at` = source clock,
  `collected_at` = our collector clock, `item_state.presented_at` = delivery clock. The
  three clocks are never conflated — coverage questions ("was this in this morning's
  window?") are answered from `collected_at` + `receipt_ref`.
- **Dedup is unchanged.** `content_hash` implements the standing rule (2026-10-05):
  canonicalized URL when present, else normalized source+title. An item is presented only
  when both its id and hash are new to the store; re-collection updates nothing silently —
  a changed body is a new `content_revisions` row upstream, and `body_ref` follows the
  revision the digest froze.
- **Traceability chain** for any presented item:
  `items.receipt_ref` → collect receipt (source, window, failures) →
  `items.body_ref` → exact stored body/revision → `items.url` → original source page.
  Nothing the secretary says lacks this chain.

### 1.3 How the existing flow feeds it

No collector changes. One new step after `digest`, one adapter change:

```
collect.py ──► evidence/units-<date>.json ──► ingest ──► few.sqlite3 (contents/revisions)
                                                          │
linkedin_to_units / superlinear_to_units (unchanged)      ▼
                                                   digest ──► digested/<date>.json
                                                          │
                                                          ▼
                                          NEW: items_sync (after digest, before compose)
                                            • one items row per digested selection
                                              (item_id = content_id, body_ref = revision_id,
                                               digest_score, category, key_figures)
                                            • for the two digest units: one child row per
                                              post, read from linkedin/superlinear feed
                                              stores for the unit's day (NOT parsed out of
                                              the flattened body text)
                                            • item_state rows initialised 'unseen'
                                            • idempotent on (content_hash, briefing_date)
```

`compose`/`synthesize` (article + podcast) become **renderers over the store** (§3), no
longer pipeline stages the delivery waits on.

Category and key-figures extraction move to `items_sync`: key figures are extracted from
the frozen body with their measurement basis (the briefing-style rule — a figure without
its basis is not stored); categories per §1.4. Both are stored once, so every rendering
and every conversation turn reads the same values.

### 1.4 Category taxonomy (v1)

Fixed at the schema level (Jerry's requirement: the classification is part of the fixed
layer). Derived from the themes the current appendix grouping already uses, plus the
standing source packs:

`geothermal` · `ai-frontier` (model/lab announcements) · `ai-research` · `careers` ·
`credentials` · `company` · `community` · `commentary` · `markets` · `personal-projects`

One primary category per item (presentation grouping), stored at sync time. Reclassifying
later = an `item_events` entry + column update; history is not rewritten.

---

## 2. Interaction skill

Full draft: **`briefing-interactive.SKILL.md`** in this folder. Summary of the mechanics:

**Session lifecycle**

1. **Open** — Jerry: "今天有什么值得关注的？" / "What's worth my attention today?"
   Skill runs the agenda query: today's items grouped by category with unseen counts,
   top-level items in digest-score order. The secretary speaks the scan (≈30 s): counts,
   categories, the top 3–5 headlines. Nothing is marked yet.
2. **Present loop** — for each item: gist first (one or two sentences, figures with
   basis), then stop. Jerry drives from there. Every presentation writes
   `state='presented'`, `presented_at`, and an `item_events` row **before** moving on —
   so an interrupted session resumes exactly where it stopped, and no item is ever
   presented twice across sessions unless Jerry asks to revisit.
3. **Close** — when Jerry stops or the queue empties: report the residue — N unseen
   (by category), N skipped, follow-ups dispatched and their status. Unseen items stay
   `unseen` and surface in the next session's agenda scan (flagged as carried over);
   they are never silently dropped.

**Moves and cues** (bilingual; Jerry mixes Chinese/English mid-sentence)

| Move | Cues (examples) | System action |
|---|---|---|
| Skip | "跳过" / "下一个" / "skip" / "not interested" / "这个不用" | `state='skipped'`, event logged, advance immediately — no summary of the skipped item |
| Expand | "展开讲讲" / "细说" / "tell me more" / "为什么" | `state='expanded'`; answer from the stored body (§2 grounding), then offer the queue again |
| Explain | "这是什么意思" / "explain X" (a term/figure inside the item) | Answer scoped to the item's body + its key figures; if the body doesn't cover it, say so and offer a follow-up dispatch instead of improvising |
| Dispatch follow-up | "这个深挖一下" / "给我做个研究" / "research this" / "盯着这个" | Create `followups` row (kind, Jerry's words, item_id), capture via the existing focu intent path for research; report the followup id back in-session |
| Jump | "先讲地热的" / "go to the OpenAI one" | Reorder the in-session queue by category/item; states untouched |
| Revisit | "回到刚才那个" / "go back" | Re-present from store; event 'revisited' |

**Grounding rule for expand/explain.** Answers may only use: the item's stored body
(via `body_ref`), its `key_figures`, and — for context — other items in the same store.
No web fetch, no model-knowledge fill-in during the briefing session. If the body doesn't
answer the question, the secretary says exactly that and offers dispatch (which *can* go
to the web, as a tracked follow-up). This keeps every spoken claim traceable to
`item_id` → body → source URL.

**Digest units.** The LinkedIn/Superlinear units present as one agenda line with a post
count; Jerry can enter the unit ("里面的都讲讲" / "展开") and then skip/expand per post —
sub-items carry their own state, so a 50-post unit never has to be read flat (this is the
structural fix for the 38:49 flat-fallback failure mode: length is now Jerry-controlled,
not render-controlled).

**Session state** lives in `item_state` + `item_events` + `sessions` — not in the
conversation. A session can be voice or text, can be interrupted and resumed hours later,
and the state survives because it's in the DB, not in chat context.

---

## 3. Coexistence with the reader and the fixed renderings

- **Reader unchanged as a browser of the same content.** The published reader already
  renders items from deliveries built out of `few.sqlite3`; under this design it becomes
  one view over the item store (it can even show state: presented ✓ / skipped). No reader
  migration is required for the interactive path to work.
- **Article** = a rendering: agenda + panels generated from `items` for a date, on
  demand ("把今天的导出成文章") instead of by default every morning.
- **Podcast** = a rendering: synthesize the items still `unseen`/`presented` (or all, on
  request). The NR-1 timeout defect and the QC-gate appendix problem both shrink: the
  script is assembled from stored gists/bodies per item, and Jerry's skip choices are
  already recorded, so a "catch-up audio" render contains only what he hasn't heard.
- **Nothing is lost on a no-session day.** Items sit in the store `unseen`; the next
  session's agenda includes them as carry-over. The morning cron's job reduces to
  collect → ingest → digest → items_sync (+ coverage receipt), which is the part that
  already works reliably.

---

## 4. Open questions for Jerry

1. **Does the morning fixed podcast survive at all?** Recommended default: keep it as an
   *on-demand render* only (no automatic 05:44 synthesis); the live session is the
   primary delivery. (If he still wants an automatic audio for drives, the render can be
   scheduled — but that re-imports the NR-1 timeout problem as a daily failure surface.)
2. **Carry-over horizon for unseen items:** how many days back does the agenda scan
   reach? Recommended default: today + yesterday; older unseen items drop out of the
   spoken agenda but stay in the store/reader. (Changes the agenda query and the
   perceived completeness of "did I miss anything?")
3. **Skip permanence:** is a skip final, or should skipped items be re-offered once
   (e.g. at week level)? Recommended default: final for the day; skipped items remain
   listed in the reader and in `list --state skipped`, never re-spoken unless requested.
4. **Digest-unit default granularity:** when the agenda reaches the LinkedIn unit, should
   the secretary default to (a) headline-scan of all posts with per-post drill-in, or
   (b) theme-grouped gist (today's appendix style)? Recommended default: (a) — it matches
   the skip-fast interaction model; (b) pre-commits to an editor's grouping he may not
   share. (Changes default session flow for the two largest units.)
5. **Follow-up dispatch scope:** from an item, which dispatch kinds should the skill
   offer — research only, or also reminders / watch-this-topic? Recommended default:
   research + "watch" (adds the topic to a follow list checked in later briefings);
   reminders stay with the existing tracking system, not this skill.

---

## 5. Prototype

In this folder: `build_store.py` (ingest), `briefing_store.py` (CLI: `agenda`, `list`,
`show`, `mark`), `items.sqlite3` (2026-12-07: 65 items), `test-results.md` (actual runs).
The prototype copies bodies into its own DB for self-containment; production references
them in place per §1.2.

---

## 6. V2 — the bullet layer (Jerry's refinement, 2026-12-07, after the live voice test)

Jerry confirmed the direction and specified the main optimisation: the detail stays in
the store, but **first contact is a pre-computed layer of condensed bullet points**.
The secretary's first pass reads bullets only — emphasis first, maximally concise —
and every bullet is graph-linked down to the items, their stored bodies, and the
original URLs, so any follow-up can trace exactly where the detail lives.

### 6.1 What a bullet is

A bullet is a **derived, pre-computed presentation node**: one short factual sentence
(or a tight cluster of clauses), generated from stored item fields only
(title/gist/body/key_figures) — never from model knowledge, never hand-edited.
Bullets are stored in the briefing language (English, per briefing-style Req #15);
stored bodies keep their original language.

```sql
CREATE TABLE bullets (
  bullet_id      TEXT PRIMARY KEY,   -- readable id, e.g. 'b_li_telura'
  briefing_date  TEXT NOT NULL,
  level          TEXT NOT NULL CHECK(level IN ('agenda','digest-category','item')),
  parent_item_id TEXT REFERENCES items(item_id),  -- digest unit the bullet belongs to;
                                                  -- NULL for agenda level
  text           TEXT NOT NULL,      -- the sentence the secretary may speak verbatim
  emphasis_rank  INTEGER NOT NULL,   -- order within its presentation group
                                     -- (the briefing for agenda; the parent digest otherwise)
  generated_at   TEXT NOT NULL,
  generator      TEXT NOT NULL       -- rule/script version that produced it
);
-- The graph edges: bullet -> the item(s) it summarises.
CREATE TABLE bullet_items (
  bullet_id TEXT NOT NULL REFERENCES bullets(bullet_id),
  item_id   TEXT NOT NULL REFERENCES items(item_id),
  PRIMARY KEY (bullet_id, item_id)
);
```

Levels:

| Level | Contents | When spoken |
|---|---|---|
| `agenda` | One bullet per substantive top-level item + one overview bullet per digest unit (composition in one line: what leads, what is tallied) | First contact, always, in emphasis order |
| `digest-category` | Inside one digest unit: the new-technology group header; one **tally bullet** per low-signal category (count + at most a few named specifics, links to every item in the tally); per-cluster bullets for community digests | When Jerry enters that digest |
| `item` | One bullet per item, for content that earns individual mention: new-technology discussions inside a feed digest; per-post bullets inside a community digest | On entering the digest / drilling past the category layer |

### 6.2 When bullets are generated — pre-computation

Bullets are generated **during the morning prep, after `items_sync` and before any
interaction** (new pipeline step `bullets_sync`). First contact never waits on
generation and never generates on the fly. Generation is a deterministic-ish pass over
the day's items: tally bullets are computed from stored categories (their counts are
true by construction, and the generator **asserts** every number a bullet states
against the store before committing — a mismatch fails the prep step loudly, it does
not ship a wrong count); emphasis breakouts (which posts count as new-technology
discussions) are selected by the generation rules in §6.3 over stored gists.

### 6.3 Emphasis ordering rules

1. **Substantive items before digests.** Agenda order: top-level items by digest
   score, then one overview bullet per digest unit.
2. **Inside a digest, new-technology discussions lead.** A post counts as a
   new-technology discussion when its gist describes a technology, model, system, or
   empirical technical finding — not an opinion, a hiring post, or a badge. These get
   individual `item` bullets plus one `digest-category` group header that links all
   of them. (2026-12-07 LinkedIn: 8 of 50 — Telura electric-pulse drilling, Project
   BASIR, Amazon Ergo, AWS Greenlight, Nemotron Decision Models, the harness
   comparison, the local-RAG finding, the enterprise-RAG series.)
3. **Low-signal categories are tallied, never enumerated.** Careers, credentials/
   badges, and residual commentary each collapse to ONE tally bullet: count first,
   then at most a few named specifics if they carry real information (e.g. "Los
   Alamos hiring nuclear facilities engineers"). The bullet still links every item
   in the tally, so "which ones?" is one trace away.
4. **Community digests are clustered, then per-post.** Cluster bullets
   (build reports / essays / hiring / intros) at `digest-category` level; one
   condensed `item` bullet per post beneath them.
5. **Ranks are explicit data** (`emphasis_rank` per presentation group), not a sort
   improvised at session time — the same first pass comes out identically in voice,
   text, or a rendered agenda card.

### 6.4 First-contact protocol (bullets only)

On open, the secretary reads the `agenda` bullets in rank order, wrapped only in two
standing frame lines (what's ready; where to start). Nothing else: no gists, no
bodies, no URLs, no per-post enumeration. Measured on 2026-12-07: 5 bullets,
124 words ≈ 50 s spoken; with frame lines 160 words ≈ 64 s. Entering a digest reads
that digest's `digest-category` bullets; `item` bullets are read only inside the
digest, on drill-in or when the digest is small enough that Jerry asks for all of it.

### 6.5 Drill-down path (the graph)

```
bullet ──bullet_items──► item(s) ──body_ref──► stored body / revision
                              └───url────────► original article
                              └───receipt_ref► collect receipt (provenance)
```

`briefing_store.py trace <bullet_id>` prints exactly this chain. Expansion and
explanation (§2) start from a bullet, follow its edges, and answer from the resolved
body — the grounding rule is unchanged, the bullet layer just makes the entry point
explicit and auditable. For feed posts the post *is* the original: `url` is the post
permalink and `body_ref` resolves to the feed-store row keyed by that URL.

### 6.6 Regeneration

Bullets are **derived data**: they are deleted and rebuilt per briefing_date, never
patched. Rebuild triggers: (a) the day's item set changes (re-digest, late
collection, an item added/removed); (b) any linked item's gist, category, or body
revision changes (body_ref moves to a new revision); (c) the generation rules
version changes. A rebuild re-runs the count assertions; interaction state
(`item_state`, `item_events`) is keyed by item, not bullet, so regeneration never
loses presentation history. A bullet whose linked items were all removed is dropped
with them (edges cascade by rebuild, not by FK).

### 6.7 Prototype status

`build_bullets.py` generated 2026-12-07's layer from the existing 65 items:
**32 bullets** (5 agenda / 9 digest-category / 18 item), **83 bullet→item links**,
all stated counts asserted against the store. CLI: `briefing_store.py bullets`,
`briefing_store.py trace`. Test: `test_v2.py` → `test-results-v2.md`.

## §6.5 v2.1 refinement — digest spotlight balance (Jerry, 2026-12-07, live voice test #2)

The agenda bullet for a digest (LinkedIn 50 / Superlinear 10) is TOO compressed alone. First pass balance rule: each digest's agenda bullet is followed, in the same first pass, by a short spotlight naming the few items worth attention inside that digest (drawn from its stored item-level bullets, highest emphasis first — for LinkedIn the new-technology discussions; for Superlinear the substantive build reports), roughly 3–5 named items in one breath, one clause each. Everything else in the digest stays tallied (counts only). Total first pass stays ~1–1.5 minutes. The spotlight items must be pre-computed into the store like all bullets (a spotlight flag / sub-bullets under the digest's agenda bullet), never improvised at read time.

## §6.6 v2.2 refinement — synthesis, not enumeration (Jerry, 2026-12-07, live voice test #3)

Supersedes the §6.5 spotlight-list approach. A digest's first-pass unit is a pre-computed SYNTHESIS: an integrated, condensed paragraph (or two) per digest, produced at prep time, never an item-by-item list and never improvised at read time. Similar posts are merged inside the synthesis. Interest filters are part of the synthesis rules: for LinkedIn, surface (a) new technologies / noteworthy new developments and (b) roles plausibly relevant to Jerry; everything else is compressed to a closing count or dropped. For Superlinear, synthesize from the posts' titles, merging look-alikes. Target: within ~1 minute total for the digest portion of the first pass, Jerry knows what the 50 and the 10 mainly contain. Enumeration (category tallies, item bullets) exists only below the synthesis, reached on drill-in via the graph links.

---

## 7. Final settled form — v2.2, approved 2026-12-07

Jerry approved this design on 2026-12-07 after three live voice tests and ordered it
synced to the focu repo. The production briefing (fixed article + podcast, 05:44 cron)
is **unchanged** until he separately orders implementation of this design.

The v2.2 rule, consolidated (this section is the authoritative statement; §6.5's
spotlight variant is superseded):

- **(a) Synthesis, not enumeration.** Digests are NOT reported item-by-item. Each
  digest (e.g. the LinkedIn day's 50 posts, the Superlinear day's 10 posts) is
  **pre-synthesized at ingest** into one condensed, merged paragraph — similar items
  merged, pre-processed, highly distilled — so Jerry grasps the whole digest in
  about a minute.
- **(b) First pass reads stored text only.** The first pass speaks ONLY the stored
  agenda bullets and the stored digest syntheses. Nothing is improvised from the
  secretary's context or memory — live test #2 caught exactly that failure (the
  secretary reporting from memory instead of the store), and this rule is the fix.
- **(c) Focus filters are synthesis rules.** For LinkedIn, the synthesis surfaces, in
  order: new-technology discussions; noteworthy new developments; jobs possibly
  relevant to Jerry. Routine categories (other hiring, certificates/badges, general
  commentary) are tallied as counts only.
- **(d) Superlinear is distilled the same way.** Its posts are merged by theme into
  the synthesis paragraph, never listed title by title.
- **(e) Everything stays graph-linked.** Every bullet and every synthesis links to
  its item(s) → stored body → original URL, so any follow-up drills down the chain
  (§6.5) instead of re-fetching or guessing.


---

## 8. Validating practice — live session, 2026-12-08

On 2026-12-08 the owner ran a full live speech-to-speech session against the
real collected store (that day's briefing: 5 substantive items, a 50-post
LinkedIn digest, a 15-post community digest) and exercised the design end to
end: the bullets-and-synthesis first pass; a full-source drill-down of a
digest on request; expansion of one item from its stored body; source
drill-down for one item, contrasting the original reporting with the
company's own official statements; a completeness check enumerating the
stored posts below a digest synthesis; and dispatch of a full research
report from an item, captured as a tracked intent with its podcast.

The owner judged the practice to match the original Focu vision and named
the separation of the interaction layer from the database as the key of the
system. On that basis he ordered this design promoted to the **main
framework** of the Focu system (see `docs/FRAMEWORK.md`). The production
pipeline is unchanged by the promotion itself.

## 9. Open decisions (recorded 2026-12-08 — NOT decided)

Four questions from §4 remain open and are the owner's to decide. The
recommended defaults in §4 are **not adopted**; no implementation may
silently decide them:

1. **Morning auto-podcast** — survive alongside interactive delivery,
   become on-demand render only, or stop? (§4 Q1)
2. **Unheard-item carryover** — how many days back does the agenda reach
   for `unseen` items? (§4 Q2)
3. **Skip permanence** — final, or re-offered later? (§4 Q3)
4. **Dispatchable task types** — research only, or also reminders /
   topic watches? (§4 Q5)

§4 Q4 (digest-unit default granularity) is **settled** by v2.2 (§7):
synthesis first, enumeration only on drill-in.
