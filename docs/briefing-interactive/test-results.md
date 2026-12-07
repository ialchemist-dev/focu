# Prototype Test Results — 2026-12-07

Store: `items.sqlite3` in this folder, built by `build_store.py` from production data
(read-only): `~/focu-runtime/daily/digested/2026-12-07.json`,
`~/focu-runtime/linkedin/feed.sqlite3`, `~/focu-runtime/superlinear/feed.sqlite3`.
CLI under test: `briefing_store.py`. Raw logs: `test-run-1.log`, `test-run-2.log`,
`test-run-3.log`.

## 1. Ingest

```
$ python3 build_store.py
ingested: top=5 sub=60 total_rows=65
  category: commentary 29 · community 13 · credentials 12 · careers 7
            geothermal 2 · ai-frontier 2
```

- 5 top-level items = the frozen Dec 7 digest selection (TerraWave/ThinkGeoEnergy,
  LinkedIn unit, Superlinear unit, Anthropic midterms, OpenAI–AWS).
- Sub-item expansion **was supported**: the two digest units were expanded from their
  feed stores (not by parsing the flattened body): **50 LinkedIn posts + 10 Superlinear
  posts** for day 2026-12-06, each linked via `parent_id` to its digest unit, each with
  its own URL, gist, collected timestamp, and state row.
- Note: prototype categories come from coarse keyword rules in `build_store.py`
  (e.g. one LinkedIn post from the Society of Petroleum Engineers lands in `geothermal`).
  Production assigns categories at `items_sync` time per design §1.4.

## 2. Agenda (session opening)

```
$ briefing_store.py agenda
AGENDA 2026-12-07: 65 items in store
  commentary 29 (29 unseen) · community 13 (13) · credentials 12 (12)
  careers 7 (7) · geothermal 2 (2) · ai-frontier 2 (2)
Top-level items (digest score desc):
  [unseen] ThinkGeoEnergy      TerraWave raises $22M to fund laser drilling technology for geothermal
  [unseen] LinkedIn Feed       LinkedIn Feed — Sunday, December 6, 2026
  [unseen] Superlinear Academy Superlinear Academy — Sunday, December 6, 2026
  [unseen] Anthropic Official  Looking back on the 2026 midterms
  [unseen] OpenAI Official     OpenAI and AWS expand partnership at re:Invent
```

## 3. Category listing

```
$ briefing_store.py list --category geothermal
2 items
  [unseen] geothermal  LinkedIn Feed    Society of Petroleum Engineers International …
  [unseen] geothermal  ThinkGeoEnergy   TerraWave raises $22M to fund laser drilling technology for geothermal
```

## 4. Full-body retrieval (expansion source)

```
$ briefing_store.py show cnt_132536e93ec7…(TerraWave)
TITLE: TerraWave raises $22M to fund laser drilling technology for geothermal
SOURCE: ThinkGeoEnergy  URL: https://www.thinkgeoenergy.com/terrawave-raises-22m-to-fund-laser-drilling-technology-for-geothermal/
PUBLISHED: 2026-12-07T08:33:00+00:00  CATEGORY: geothermal
KEY FIGURES: ["$22 million"]
BODY_REF: few.sqlite3:content_revisions/rev_080651905a87ed8b705bbb5d05e88e8785e961cd00725d839d13a6961974e5df
RECEIPT: evidence/receipt-2026-12-07.json
--- BODY ---
Startup TerraWave Energy has emerged from stealth with the closing of a $22 million
funding round to support laser drilling technology for geothermal. … the company has
drilled a one-meter vertical bore through hard rock using laser energy, and has raised
USD 22 million in an oversubscribed funding round … technology … up to 450 ºC …
(full stored body: 3,825 chars, returned verbatim)
```

Traceability verified in one record: source URL, revision pointer into `few.sqlite3`,
and the day's collect receipt are all on the item.

## 5. State transitions + audit trail

```
$ mark <TerraWave> presented   → unseen -> presented
$ mark <TerraWave> expanded    → presented -> expanded   (detail: "Jerry asked for the technical principle")
$ mark <TerraWave> followup    → expanded -> followup    (detail: "Focu research commissioned: thermal drilling (laser/microwave) principles")
$ mark <Anthropic midterms> skipped → unseen -> skipped

$ briefing_store.py events <TerraWave>
  2026-12-07T17:27:58+00:00  [proto-session-1] unseen->presented
  2026-12-07T17:27:58+00:00  [proto-session-1] presented->expanded   Jerry asked for the technical principle
  2026-12-07T17:27:58+00:00  [proto-session-1] expanded->followup    Focu research commissioned: …

$ briefing_store.py list --state skipped
1 items  [skipped] ai-frontier  Anthropic Official  Looking back on the 2026 midterms

$ briefing_store.py agenda   (after the session)
  geothermal 2 items (1 unseen) · ai-frontier 2 items (1 unseen)   ← counts drop, nothing re-presented
```

Prototype simplification, flagged honestly: the prototype CLI keeps one `state` column,
so `followup` overwrites `expanded` as the *current* state — the full sequence survives
in `item_events`. The production schema (design §1.2) fixes this properly: presentation
state in `item_state` (unseen/presented/skipped/expanded), dispatches in the separate
`followups` table.

## 6. Dedup / canonicalization

```
rows: 65 · distinct content_hash: 65        (no collisions, no duplicates)
content_hash('https://x.com/a/status/1?utm_source=feed#frag')
  == content_hash('https://twitter.com/a/status/1')   → True
canonical_url('https://Twitter.com/a/status/1?utm_medium=x#top') → https://x.com/a/status/1
sub-items per parent: LinkedIn Feed 50 · Superlinear Academy 10
```

## Verdict

The store + retrieval layer works end to end on real Dec 7 data: ingest with dedup,
agenda scan by category, per-category listing, full-body fetch with provenance, and
state transitions with an audit trail — the exact operations the interaction skill
(design §2) is specified against. The voice/conversation layer was not exercised (out
of scope for this test, per the commission).
