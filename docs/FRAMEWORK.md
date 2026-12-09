# Focu — Main Framework: the Interactive Briefing Architecture

Status: **MAIN FRAMEWORK of the Focu system**, effective 2026-12-08 by owner
decision. This document designates the architecture; the authoritative detailed
specification is [`docs/briefing-interactive/design.md`](briefing-interactive/design.md)
(design v2.2, approved 2026-12-07, §7 is the settled form), and the interaction
skill draft is
[`docs/briefing-interactive/briefing-interactive.SKILL.md`](briefing-interactive/briefing-interactive.SKILL.md).

Promotion history: designed and prototype-tested 2026-12-07 (three live voice
tests); validated in a full live practice against the production store on
2026-12-08 (§5 below); promoted to main framework by the owner the same day.
The fixed article/podcast pipeline remains in production and is **not**
changed by this promotion — under this framework it is reclassified as a set
of renderings of the store (§3). Implementation of the interactive path as
the production default is a separate, later order.

---

## 1. The core insight

The key architectural decision of Focu is the **separation of the
user-interaction layer from the database**:

- A background pipeline collects, stores, and prepares content continuously,
  with no user present.
- The user meets that stored content only through a **live conversation** —
  in practice, real-time speech-to-speech interaction — which queries the
  store and reports from it, item by item, under the user's direction.

Because interaction and storage are separate systems, the conversation can be
as light or as deep as the moment demands — a one-minute scan, a single-item
expansion, a drill-down to the original source — while the store remains the
single, auditable record of what was collected, what was said, and what was
skipped. This is what makes the delivery feel like a secretary's briefing
rather than a published product: the secretary reports; the user directs.

## 2. Architecture: two systems

### 2.1 The item store (database layer)

A fixed-schema item database, built by the background pipeline:

- **Collection** runs unattended on a schedule from user-registered sources
  only (no recommendations, no algorithmic feeds). Every item carries its
  source, `published_at` (source clock), `collected_at` (collector clock),
  category from a fixed taxonomy, key figures with their measurement basis,
  and a provenance receipt. Bodies are referenced, not copied; every item
  traces to its original URL.
- **Dedup** is by content hash (canonicalized URL, else normalized
  source+title): the same source through any channel is the same item.
- **Pre-computation at ingest.** Before any interaction, ingest derives the
  presentation layer and stores it:
  - one **condensed bullet** per substantive item (one short factual
    sentence, generated from stored fields only);
  - one **pre-synthesized digest** per digest unit (e.g. a day's LinkedIn
    posts, a day's community posts): similar items merged into a single
    condensed paragraph at ingest, highly distilled — never an item-by-item
    list, never improvised at read time;
  - **graph links** from every bullet and every synthesis to the item(s) it
    summarises → stored body → original URL, so any follow-up traces to
    source in one hop.
- **Presentation state is data, not conversation memory**: per item,
  `unseen / presented / skipped / expanded`, with an append-only event log.
  A session can be interrupted and resumed; no item is presented twice
  unless the user asks to revisit it.

### 2.2 The interaction skill (interaction layer)

A live conversation — voice (speech-to-speech) or text — that reads only the
store:

- **First pass: stored text only.** The secretary speaks the agenda bullets
  and the digest syntheses, verbatim from the store, emphasis-first: what is
  ready overall, then one brief line per unit. Nothing is improvised from
  the model's own context or memory.
- **Focus filters are synthesis rules.** For the LinkedIn digest, the
  synthesis surfaces, in order: new-technology discussions; noteworthy new
  developments; jobs plausibly relevant to the user. Routine categories
  (other hiring, certificates/badges, general commentary) are **tallied as
  counts only**, never enumerated in the first pass. Community digests are
  distilled and merged by theme the same way.
- **The user drives.** At any point the user can skip an item (advance
  immediately, no summary of the skipped item), demand expansion of an item
  from its stored body, ask for an explanation scoped to the item, jump to a
  category or item, or revisit an earlier item.
- **Drill-down follows the graph.** Expansion answers from the stored body;
  a further step can go to the original reporting at the item's URL (e.g.
  the original article, plus the subject's own official statement) and
  contrast framings — still anchored to the item.
- **Task dispatch from an item.** The user can commission follow-up work
  directly from an item in the conversation (e.g. a full research report);
  the dispatch is recorded against the item, so the work product traces back
  to the item that prompted it.
- **Grounding rule.** During a briefing session the secretary's claims come
  from the store (item body, key figures, same-store context) or from a
  drill-down the user requested. If the store does not answer a question,
  the secretary says so and offers a dispatch instead of improvising.
- **Live-delivery rule.** When the user asks for the briefing in a live
  session, the secretary delivers the briefing itself — never narration
  about the process, the preparation, or the system.

## 3. Renderings are not the delivery

The fixed **article**, the fixed **podcast**, and the **reader** are
renderings of the same store — views generated from stored items, on the
same traceability chain. They remain useful (an article for the record, an
audio render for hands-free listening, the reader for browsing), but they
are **not the primary delivery**. The primary delivery is the live
interaction of §2.2. Pipeline stages that compose and synthesize fixed
products are, under this framework, renderers over the store rather than
stages the delivery waits on.

## 4. What stays unchanged

- Source registration, collection schedules, and the coverage/limits
  accounting are unchanged.
- The production fixed pipeline (morning article + podcast) continues to run
  as a rendering until the owner separately orders the interactive path to
  replace it as the production default.
- Research reports keep the frozen-facts workflow
  (`docs/research-reports/`); a research dispatch from an item follows that
  same workflow.

## 5. Validating practice — live session, 2026-12-08

On 2026-12-08 the owner ran a full live speech-to-speech session against the
real collected store (that day's briefing: 5 substantive items, a 50-post
LinkedIn digest, a 15-post community digest). Exercised, end to end:

1. **First pass** — agenda bullets for the substantive items, then the two
   digest syntheses (new-technology items surfaced first; hiring and badge
   posts tallied only). The whole collection was grasped in minutes.
2. **Full-source drill-down** — for one item, the secretary left the digest
   layer and reported the underlying feed content item by item on request.
3. **Expansion on demand** — one item (an AI-agent containment technique)
   was expanded from its stored body in-session.
4. **Source drill-down** — for one item (a geothermal drilling record), the
   secretary retrieved and contrasted the original reporting (a magazine
   feature) with the company's own official statements (website and press
   release), including dates, figures, and what each side did and did not
   claim.
5. **Completeness check** — the user asked what else the community digest
   contained beyond the synthesis; the secretary enumerated the remaining
   stored posts from the store (the layer below the synthesis).
6. **Task dispatch** — from the drilled-down item, the user commissioned a
   full Focu research report (company framing vs. external framing,
   scientific-support audit, underlying principles), captured as a tracked
   research intent with its podcast.

The owner judged the practice to match the original Focu vision and named
the separation of interaction from database (§1) as the key of the system.
That judgment is the basis for this promotion.

## 6. Open decisions (owner's to make — recorded, not answered)

The following remain **open**. They are recorded here so no implementation
silently decides them; the recommended defaults in design.md §4 are
**not** adopted until the owner rules.

1. **Morning auto-podcast** — does the automatic morning fixed podcast
   survive alongside the interactive delivery, become an on-demand render
   only, or stop?
2. **Unheard-item carryover** — how many days back does a session's agenda
   reach for items still `unseen`?
3. **Skip permanence** — is a skip final, or are skipped items re-offered
   (e.g. at week level)?
4. **Dispatchable task types** — which kinds of follow-up can be dispatched
   from an item (research only, or also reminders, topic watches, …)?

## 7. Pointers

- Detailed spec: `docs/briefing-interactive/design.md` (v2.2; §7 settled
  form; §4 the same open questions with candidate defaults).
- Interaction skill draft: `docs/briefing-interactive/briefing-interactive.SKILL.md`.
- Prototype and test records: `docs/briefing-interactive/` (`build_store.py`,
  `build_bullets.py`, `briefing_store.py`, `test-results*.md`).
- Briefing voice/style rules: `references/briefing-style.md`.
