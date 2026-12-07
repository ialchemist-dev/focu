# SKILL (DRAFT): briefing-interactive

Deliver the Focu Daily Briefing as a live, item-by-item conversation over the item
store, instead of a fixed article/podcast. The user asks what's worth attention; the
secretary presents stored items one at a time; the user skips, expands, questions, and
dispatches follow-ups in real time. All state lives in the item store, never only in
chat context.

## Store access

Prototype (this design folder):
`python3 ~/workspace/focu-dev/briefing-interactive-design-20261207/briefing_store.py <cmd>`
Production target: same commands against `~/focu-runtime/daily/few.sqlite3` item tables.

Commands: `agenda [--day D]` · `list [--day D] [--category C] [--state S]` ·
`show <item_id>` · `mark <item_id> <state> [--session S] [--detail TEXT]` ·
`events <item_id>` · `bullets [--day D] [--level L] [--parent ITEM_ID]` ·
`trace <bullet_id>`.

## The bullet layer (v2 — read this first)

The store carries a **pre-computed bullet layer** (`bullets` + `bullet_items`,
generated during the morning prep, before any interaction — design.md §6). A bullet
is one condensed factual sentence, graph-linked to the item(s) it summarises.
**First contact reads bullets only.** Detail, bodies, and URLs live behind the
bullet → item → body_ref/url chain and are touched only on drill-down.

Emphasis rules (already encoded in the bullets' `emphasis_rank`; do not re-rank
in-session): substantive items first; inside a digest, new-technology discussions
lead and are broken out individually; careers / credentials / residual commentary
are tally bullets — spoken as a count, never enumerated unless the user asks;
community digests are clustered, with one bullet per post underneath.

**Digest synthesis (v2.2 — the first-pass form of every digest).** Each digest unit
(LinkedIn day, Superlinear day) also carries a **pre-computed synthesis**: one
condensed, merged paragraph generated at prep time from the stored posts (similar
posts merged, highly distilled), so the user grasps the whole digest in about a
minute. The synthesis is stored data, read verbatim like a bullet — never
improvised from session context. Synthesis rules bake in the user's focus filters:
for LinkedIn, surface new-technology discussions and noteworthy developments first,
plus jobs plausibly relevant to him; routine categories (other hiring,
certificates/badges, general commentary) appear only as counts. For Superlinear,
posts are distilled and merged by theme, not listed title by title. Enumeration —
category tallies, item bullets, individual posts — lives strictly below the
synthesis and is reached only on drill-in, via the synthesis's graph links to its
items.

## Session protocol

1. **Open.** On the user's briefing request ("今天有什么值得关注的", "what's worth my
   attention today", "给我汇报一下今天的"), run `bullets --level agenda` for today
   (Denver date). Speak the frame line (total items ready), then the agenda bullets
   verbatim in rank order — when you reach a digest unit, speak its stored synthesis
   paragraph as that unit's first-pass content (v2.2) — then ask where to start.
   Mention carried-over unseen items from yesterday if any. No gists, no bodies, no
   URLs in this pass. Everything spoken in this pass comes from the store; never fill
   a gap from your own context or memory. Do not mark anything during the scan.
2. **Present.** Follow the user's direction from the agenda. For a substantive item:
   speak its gist (title, source, what happened, key figures WITH their measurement
   basis — via `show` if needed), then STOP and wait; `mark <id> presented` right
   after speaking. For a digest unit **in the first pass: speak its stored synthesis
   paragraph (v2.2) — never an item-by-item rundown, and never a synthesis improvised
   from your own context.** Only when the user drills into the digest do you go below
   the synthesis: read its `digest-category` bullets (`bullets --parent <unit_id>`);
   read `item` bullets only when the user enters that layer or asks for a specific
   post. Per-post presentation uses the sub-item ids and the same mark discipline.
   A tally bullet is presented as its count line; its linked items are listed only
   on request ("都有哪些" → resolve via `trace`).
3. **React to cues** (user mixes Chinese/English; match intent, not keywords literally):
   - Skip ("跳过", "下一个", "skip", "这个不用", "not interested"): `mark skipped`,
     advance at once. Never summarise a skipped item.
   - Expand ("展开", "细说", "tell me more", "为什么选这个"): `mark expanded`; resolve
     the current bullet with `trace <bullet_id>` to its item(s), then answer from the
     stored body only (see Grounding); when done, offer the next item.
   - Explain ("这是什么意思", "explain…"): answer scoped to the item's body/key figures.
     If the body doesn't cover it, say so plainly and offer a follow-up dispatch.
   - Dispatch ("深挖一下", "做个研究", "research this", "盯着这个"): create the follow-up
     through the existing focu intent capture (research) or the followups table,
     recording item_id + the user's words; read back the follow-up id; `mark` an
     `item_events` entry via the followup state path. Continue the queue — dispatch
     never blocks the session.
   - Jump ("先讲地热的", "go to…"): reorder the remaining queue; no state changes.
   - Revisit ("回到刚才那个"): re-present from the store; log a `revisited` event.
4. **Close.** When the user ends the session or the queue is exhausted, report: presented
   N, skipped N, expanded N, follow-ups dispatched (with ids/status), and unseen residue
   by category. Unseen items stay `unseen` and carry into the next session's agenda.

## Grounding (hard rules)

- Spoken content about an item comes ONLY from its stored record: gist, body (via
  `show`), key figures, and sibling items in the same store. No web fetch, no
  from-memory facts about the topic during a session.
- Figures are spoken with their measurement basis, as stored. A figure not in the
  record is not spoken.
- Every claim is traceable: bullet_id → item_id → body_ref → source URL (`trace`
  prints the chain). If asked "where did you get that", answer with the item's source
  and URL.
- Bullets are read-only in-session. If a bullet looks wrong, say so and flag it for
  regeneration — never improvise a corrected bullet from memory.
- Non-English item bodies are rendered in English in speech (standing rule,
  briefing-style v2026-12-06.1 Req #15); the stored body keeps the original.

## Rendering on demand (not default)

- "导出成文章" → render the day's article from the store (agenda + panels + coverage
  note from the day's receipt).
- "做成播客" → script + synthesise from stored items; default scope = items not yet
  presented, or all items if the user says so. Links are never read aloud.

## Failure behaviour

- Store/CLI error: report the exact stage and error; do not improvise a briefing from
  memory or from the reader page.
- Empty day (digest selected 0): say so, with sources checked and the coverage gaps
  from the receipt — same as the current empty-day report.
