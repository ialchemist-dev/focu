# Visual summary format: the Verdict Ladder for research (explainer + poster heritage)

**Version:** v2026-12-05.1 (2026-12-05)
**Owner decision:** 2026-11-27 — research reports and Daily Briefings are delivered as a
conclusion-first explainer article with a one-page poster as the item's cover/summary image.
**Owner correction:** 2026-11-28 — a research item's body is NOT the explainer alone and
NOT three layers. It is ONE continuous reading page in two parts: (1) the conclusion-first
explainer as the summary, then (2) the detailed research as a reorganized, edited,
illustrated article (§2A). The poster is the cover / quick preview only. The #49-era
reader build violated this (the explainer replaced the full text inside a fixed-height
iframe); v2026-11-28.2 specifies the corrected structure and rendering.
**Owner decision:** 2026-12-05 — research reports adopt the **Verdict Ladder**
(Pattern A of the 2026-12-03 agent-era presentation research, §8) as their default
structure: five layers (§2B) — verdict block, structured brief, claim table, evidence
layer, methods & loss account — with the presentation parameters of §2B.6 (three
reading modes, standard by default; claim table top-N default view; evidence and
loss-account layers collapsed by default). The poster is demoted to a claim-table-derived
navigation map / thumbnail (Pattern E, §3 as amended). Three samples built in this
structure were read and approved by the owner on 2026-12-05; the length parameters come
from the owner's same-day feedback and the tightened sample he approved.
**Status:** spec adopted. Reader/publisher integration (issue #49) landed on 2026-11-28;
§4 defines the shipped delivery contract. The Verdict Ladder is the research page's
internal structure (kit template + checker, §2B.7); it changes no delivery signal, no
job and no other style file by itself.

**Applies to:** the Verdict Ladder (§2B) applies to `user_initiated` research reports.
`daily_compilation` Daily Briefings keep the v2026-11-28.2 mapping unchanged (agenda
card plus one panel per covered item); the ladder does **not** apply to briefings in
this version — a briefing variant (Pattern B) is a separate, later decision.

**Extends:** [docs/research-reports/README.md](README.md) (the frozen-facts workflow:
mission → report.md + sources-key + claims.json → `frozen.sha256`) and, for briefings,
`references/briefing-style.md` (content rules, agenda, boilerplate ban). Where this spec and
`docs/cover-style.md` conflict for an item delivered under this format, this spec wins for
that item (§3, last bullet).

**Trial basis:** on 2026-11-26/27 the same frozen report (speech-to-speech models) was
rendered three ways — an Archify-style explainer page, a Paper2Poster-style one-page poster,
and an AntV infographic set. The owner picked the combination specified here: explainer as
the body, poster as the cover. Trial artifacts are owner-side and stay outside this repo,
per the workflow README. The Verdict Ladder's trial basis is the 2026-12-03 presentation
research and the three owner-read samples of 2026-12-05 (speech-to-speech models, the
NVIDIA 2026-12-04 selloff investigation, the 1 m LiDAR national baselines report), each
reworked from its frozen package with no new facts.

## 1. Principles

- **Frozen facts only.** Every number in the explainer and the poster comes from the frozen
  claims (research: `claims.json`; briefing: the frozen daily selection and the covered
  items' articles). Derived values show their formula. Nothing is invented, rounded away,
  or merged across measurement protocols.
- **Derived, never replacing.** The frozen full text stays canonical underneath: for
  research, the frozen `report.md` in the research package; for a briefing, the covered
  items' individual articles. The explainer and the poster are reading formats derived
  from it. Corrections follow the existing rules (addenda / new attempt), never a silent
  edit of a derived format.
- **Text stays text.** Figures are rendered as real text by a deterministic renderer from
  structured data. A number is never baked into an AI-generated image: image models garble
  digits, and a baked-in figure cannot be checked or corrected (trial finding). Under the
  Verdict Ladder this extends to every layer: all content is searchable, selectable,
  linkable and diffable; an image appears only when the image *is* the evidence (a chart,
  a diagram of a real mechanism, a screenshot), always with a text equivalent carrying
  the same claims.
- **No third-party branding.** The deliverable carries no producing tool's name, logo,
  footer, theme chrome or license block. (The trial explainer shipped with its tool's
  brand footer and embedded notices; that must be stripped or configured off before
  delivery.)
- **Calm, not bait.** `docs/cover-style.md`'s rule above all others applies unchanged:
  visuals serve calm digestion, never engagement capture.
- **The ladder evolves, it does not replace.** Verdict Ladder layers 2 and 4 are the
  evolution of the two-part structure of §2 + §2A (structured brief ← conclusion card;
  evidence layer ← the detailed article), and layers 1, 3 and 5 are additions on top of
  it. The frozen-facts discipline above — registry, freeze, addenda, checker — is
  unchanged and governs every layer.
- **Uncertainty is numeric.** Confidence is stated as a number (0–100) with a range,
  never as a bare verbal hedge ("likely", "robust"). Words may label a number; they may
  not substitute for one.

## 2. The explainer body — Part 1: the summary

**The combination rule (v2026-11-28.2).** For a research item, the poster (§3) is the
cover and quick preview; the body is one continuous page in two parts — this section's
explainer summary first, then the detailed article of §2A. Neither part is optional and
neither replaces the other: a reader who stops after Part 1 has the answer and its
grounds; a reader who continues gets the full research, edited for reading. (Briefings
keep their existing mapping — agenda card plus one panel per covered item in the
markdown body; §2A applies to research items.)

**Status under v2026-12-05.1 (research items).** §2B governs the summary part of a
research item: the conclusion card of item 1 below is superseded by the verdict block
(§2B.1) plus the structured brief (§2B.2), and the claim table (§2B.3) is added. Items
3–9 below remain in force as rules of the evidence layer (§2A). The Daily Briefing
mapping in item 1 is unchanged.

One explainer per item, structured as follows.

1. **Opening card, first.**
   - *Research:* the **conclusion card** — a one-paragraph answer to the mission question,
     then 3–5 cited reasons. Each reason carries at least one citation into the source
     registry. A reader who stops here has the answer and its grounds.
     *(Superseded for research items by §2B.1–§2B.2 as of v2026-12-05.1.)*
   - *Daily Briefing:* the **agenda card**. The agenda rule of
     `references/briefing-style.md` maps into this card unchanged in content: at the top,
     state how many items there are, then list each item's title and its source — factual
     listing only, no summaries, no teasers. The agenda is not dropped, and it is not
     merged into a conclusion: a multi-item briefing has no single conclusion and none
     may be invented. Item panels follow in agenda order. The spoken script is unaffected:
     its `Agenda:` paragraph stays exactly as briefing-style requires.
2. **One panel per sub-question.** Research: one panel per numbered question in the
   mission. Briefing: one panel per covered item, in agenda order, under the Daily
   coverage rules (every covered item gets its panel; nothing is grouped away). Each
   panel is self-contained: a short prose passage that states the panel's point first,
   then the evidence in the form that fits — table, chart, timeline, or callout.
   *(For research items these panels live in the evidence layer, §2A/§2B.4.)*
3. **Prose, tables and charts woven.** Numeric charts declare their data from the frozen
   claims; every charted value equals its claim value, and a derived value's caption
   shows the formula (adopts the kit page contract in the workflow README).
4. **Measurement basis is labelled where a figure appears.** Every `vendor_claim` figure
   carries its basis inline — theoretical / model-side, vendor-measured, or independent
   end-to-end measurement. Figures for the same quantity under different bases are never
   merged into one unlabelled series. (Trial: vendor latency of 160–320 ms and
   independently measured 1.09–2.33 s are different quantities that share a name; the
   explainer's latency panel separates them by basis, with vendor rows badged.)
5. **Limits get a callout, not a footnote.** Comparability warnings, saturated
   benchmarks, and could-not-verify items appear as a visible callout in the panel they
   qualify.
6. **Timelines at year granularity.** A timeline entry is a year, a name, and one line.
   Day-precision ticks are banned: they carry no information at this scale, and the
   trial renderer drew day-precision UTC ticks that shifted the displayed dates off the
   source dates and added pure noise.
7. **Sources listed.** A numbered source list closes the explainer, matching the
   registry (research: `notes/sources-key.md`; briefing: each covered item's recorded
   source). Every in-body citation resolves to it.
8. **Self-contained rendering.** The rendered explainer is a single HTML file: inline
   CSS/JS only, no external requests, no local filesystem paths (adopts the kit page
   contract). Readable at 390 px and on desktop, in light and dark.
9. **Length discipline.** The explainer is a summary, not the report. As guidance, the
   trial explainers ran at about half the frozen report's length. If a fact does not
   change the answer, it stays in the full text only.

## 2A. The detailed article — Part 2 (research items) = Layer 4, the evidence layer

Immediately after the summary, in the same document and the same continuous page, comes
the detailed part: the full research content, carried in full — not abridged to the
summary's selection. Under v2026-12-05.1 this part is Layer 4 of the ladder (§2B.4);
the rules below stand, with the additions marked.

1. **Reorganized and edited, not the raw report.** The detailed article is an edited
   reading article built from the frozen `report.md`: a clear section structure that
   follows the mission's research questions, prose edited for reading (transitions,
   signposting, dead weight removed), and the report's evidence presented in the form
   that fits — tables, charts and figures woven into the text where the summary could
   only point at them. It is not the old pre-format article text pasted back in, and it
   is not the raw report dump: the report's working apparatus (claim registers,
   freeze metadata, internal notes) stays in the package, not in the article.
   *(v2026-12-05.1 addition: section headings are claim sentences — the heading states
   the section's claim, one claim per section.)*
2. **Facts only from the frozen package.** Reorganization and editing never add,
   alter, or silently drop a material fact. Every number equals its frozen claim
   value; measurement bases stay labelled (§2.4); citations from the report are
   preserved and resolve to the same numbered source list (§2.7). Known source
   defects (a truncated or thin source report, an internal inconsistency) are
   disclosed in a visible callout in the detailed part, exactly as in the summary.
3. **Canonical source unchanged.** The frozen `report.md` in the research package
   remains the canonical full text (§1). The detailed article is a reading edition of
   it; corrections follow the addenda rule, never a silent edit of the article alone.
4. **No decorative visuals (v2026-12-05.1).** Every visual in the evidence layer is
   load-bearing: a chart or diagram generated by code from the frozen data, or an
   image that is itself evidence. Decorative illustration, stock imagery and
   generated "explainer" art are banned (coherence principle of the presentation
   research).

## 2B. The Verdict Ladder — research reports (v2026-12-05.1)

A research report's page is ONE continuous document in five layers, in this order.
Layers 1–3 are the reading surface; layer 4 carries the full research; layer 5 keeps
the compression honest. The skeleton is fixed; the density inside layer 4 follows the
topic.

### 2B.1 Layer 1 — the verdict block

Four elements, all mandatory, in this order:

- **Verdict line.** One sentence: the report's bottom-line answer to the mission
  question. Every number in it is a registered claim value that also appears in the
  claim table (§2B.3).
- **Decision needed.** The decision the report asks of the owner, in one line. When
  the report asks for none, the line says so explicitly ("Decision needed: none") —
  the line is never omitted.
- **Confidence.** A number 0–100 with a range (low–high), e.g. `85 (75–90)`, plus a
  one-line basis. The confidence covers the verdict's core narrative; known weak
  layers of the evidence are named in the brief (§2B.2), not averaged away here.
- **What would change this.** The specific evidence or event that would overturn or
  materially revise the verdict (a dated filing, a missing measurement, an official
  confirmation or denial). Generic hedges ("more research") do not qualify.

### 2B.2 Layer 2 — the structured brief

Exactly five cells, each labelled, none empty:

1. **Question** — the mission question, as asked.
2. **Answer** — the short answer (a few lines; numbers are claim-table values).
3. **Strongest evidence** — the single strongest support for the verdict, cited.
4. **Strongest counter-evidence** — the single strongest point against the verdict,
   or the weakest load-bearing part of the evidence, cited where it has a source.
5. **Not checked** — what the research did not verify, and why. This cell is never
   silently empty: when everything material was checked it says "None" and names
   what was checked. Could-not-verify items from the report land here and again in
   §2B.5.

### 2B.3 Layer 3 — the claim table

The table is rendered from the claims registry (`claims.json` + addenda); it is not
a second, hand-maintained list. It covers **all load-bearing claims**. A registered
claim that is not load-bearing may be left out of the table only if the loss account
(§2B.5) names it by claim ID.

Columns: **Claim | Value | Source excerpt | Class | Confidence**, plus a **Status**
column (new / changed / reversed vs the previous report) when a previous report on
the same mission exists.

- **Value** — the claim's registered value and unit, exactly as frozen.
- **Source excerpt** — the claim's registered supporting quote (≤ 300 chars), shown
  in the row (expandable on tap is fine; link-only is not — citation confetti is an
  anti-pattern). When the registry carries no quote, the cell carries the explicit
  marker `No archived excerpt` — never an invented quote.
- **Class** — one of the registry classes, extended by this version:
  `reported_fact`, `estimate`, `vendor_claim`, `derived`, **`single_source`**
  (the claim rests on exactly one source; the registry entry names exactly one
  source ID), **`conflict`** (two or more sources materially disagree; the registry
  entry names at least two source IDs and a `note` stating the disagreement and
  which side, if any, the report relies on).
- **Confidence** — per-claim number 0–100, recorded in the registry (`confidence`
  field) and shown in the row. Confidence is the builder's calibrated judgement of
  that claim, labelled as such in the loss account when the registry itself records
  only class and source.

Every number stated in the verdict line, the brief's Answer cell or its Strongest
evidence cell must be the value of a claim that appears in this table (the checker
enforces this, §2B.7; dates and the confidence figures themselves are exempt).

### 2B.4 Layer 4 — the evidence layer

The detailed article of §2A, unchanged in discipline: reorganized, edited,
illustrated from the frozen package; headings are claim sentences, one claim per
section; charts are generated by code from frozen data only; measurement bases
labelled; known source defects disclosed in callouts; no decorative visuals (§2A.4).

### 2B.5 Layer 5 — methods & loss account

Two parts in one layer:

- **Methods.** Sources searched and used; sources that were not available (paywalled,
  not published, not found) and what that leaves open; tools actually used. This is
  the report's existing method/limits record, kept in full.
- **Loss account.** A per-layer statement of what each compression step omits:
  what the verdict omits relative to the brief; what the brief omits relative to
  the claim table; what the claim table omits relative to the evidence layer
  (uncertainty, provenance, dissent, denominators, method — named for *this*
  report, not boilerplate). Registered claims left out of the claim table are
  named here by claim ID. Judgements the format layer added on top of the frozen
  registry (e.g. per-claim confidence numbers) are disclosed here.

### 2B.6 Presentation parameters

- **Three reading modes** in the rendered page: **Verdict only** (layer 1),
  **Standard** (layers 1–3, with layers 4–5 collapsed), **Full** (all layers
  expanded). **Standard is the default.** Switching modes changes visibility only —
  nothing is deleted, and Full always restores the complete document.
- **Claim table default view** shows the top N load-bearing claims (N ≈ 10–15,
  ranked by consequence × uncertainty), with an expand control revealing all rows;
  class filters, when offered, auto-expand the table.
- **Layers 4 and 5 are collapsed by default** in Standard mode (headings and
  expand controls visible).
- **Mobile:** the claim table renders as labelled stacked rows at phone width
  (the kit `cards` behaviour); no page-level horizontal overflow; body text ≥ 16 px;
  light mode is the default theme.
- **Text is text** (§1) and **uncertainty is numeric** (§1) apply to every layer.

### 2B.7 Production contract (kit)

- The kit page template (`docs/research-reports/kit/template.html`) implements the
  ladder: the page declares `data-focu-format="verdict-ladder"` on `<html>` and
  carries the layer ids `verdict`, `brief`, `claims`, `evidence`, `methods`,
  `loss-account` alongside the existing `overview`, `limits`, `sources`,
  `provenance` ids.
- `kit/check_report.py` enforces the ladder fail-closed for marked pages: verdict
  block present with numeric confidence in range; five brief cells present and
  non-empty; claim table present, every row carrying class, confidence and an
  excerpt or the explicit absent marker; every load-bearing number in the verdict
  line / Answer / Strongest-evidence cells present as a tabled claim value; every
  registered claim tabled or named in the loss account; loss account present with
  a per-layer itemisation; the three mode controls present with Standard the
  default. Pages without the marker keep the pre-ladder contract and checks.
- The writer-side artefact follows the same skeleton: `report.md` carries the
  verdict, the five-cell brief, the claim table (mirroring `claims.json`), the
  evidence sections and the methods & loss account (mission template,
  `templates/research-mission.md` §5).

## 3. The poster cover — demoted to a navigation map (Pattern E)

**Status under v2026-12-05.1.** The poster is no longer a summary artefact in its
own right. What survives of this section: the poster is generated **from the claim
table** (§2B.3), serves as the item's **list-card thumbnail and an in-page
navigation map** (tapping a node jumps to that claim's evidence), and is **never
the only artefact** and **never carries text that exists nowhere else** in the
report. The reader behaviour this formalizes already shipped on 2026-11-29 (no
poster inside the article view; the poster remains the list-card thumbnail).

Superseded by this version, for research items:

- the poster's role as "the item's cover image and first visual: what the article
  view opens with" — the article view opens with the verdict block;
- the required-element list (takeaway band, KPI chips, hero figure, supporting
  panels, closing block) as *content-bearing* elements — as navigation nodes they
  may persist, but each must map to a claim-table row and add no new text;
- the 250–500-word copy budget — a navigation map carries labels, not copy.

Unchanged:

- **Numbers only from frozen claims.** Claim IDs are annotated in the poster's copy
  source (`poster_copy.md`, kept with the package) for provenance; they are not printed
  on the poster.
- **Editable source kept.** The poster's editable source (PPTX or equivalent) is kept
  alongside the PNG in the delivery folder / research package as the source of record.
  Only the PNG enters the published bundle (§4). Poster text is real text in that
  source — §1's no-baked-in-text rule applies to the poster exactly as to the body.
- **Cover export size.** The copy that enters the bundle (`cover.png`) is exported at
  at most 2048 px on the long edge; bundles are immutable snapshots and the trial PNG
  was 4800×3600 (~1.9 MB). The full-resolution PNG stays with the research package.
- **Relation to `docs/cover-style.md`.** That file's "no readable text" rule governs
  decorative covers (the procedural fallback). A poster cover under this spec is a
  navigation graphic whose labels come from the claim table, and is exempt from the
  no-text rule by design. The anti-bait rule (§1) is not exempted.
- *Briefings:* the §3 poster as specified in v2026-11-28.2 (agenda-band cover)
  remains the briefing behaviour in this version; the demotion above is recorded
  for research items, and any briefing change is a separate decision.

## 4. One delivery: files and current integration state

A delivery folder under this format carries:

| File | Role | State today |
|---|---|---|
| `content.json` | Unchanged (origin, podcast_mode, covered ids, …) | — |
| `article.md` | The two-part body in markdown form: the summary first (opening card as the first section, one section per panel, GFM tables), then the full detailed article (§2A). The permanent fallback twin of `article.html` — the two must carry the same content in the same order. For briefings it must keep passing the publisher's daily gates (`find_boilerplate`, `dangling_visual_refs`), which run on this file. For research items under v2026-12-05.1 the markdown carries the same five layers as the page (verdict, brief, claim table, evidence, methods & loss account). | **Works** — the publisher turns it into `article_blocks`; the reader renders blocks natively whenever the HTML body is absent or cannot be injected |
| `article.html` | The two-part body (§2 + §2A) as one self-contained HTML document (§2.8). For research items under v2026-12-05.1 it is the five-layer ladder page (§2B) built from the kit template. Never ship it without `article.md`. | **Works (issue #49; rendering corrected in v2026-11-28.2)** — with `body_format` set (below) the publisher validates it and publishes it as `formats.explainer`; the reader fetches the bundle-local document and injects its content into the article page under scoped CSS, so poster, summary and detailed article read as one continuous page — no iframe, no inner scrolling. The markdown blocks are the fallback when injection fails or no explainer exists. Without the flag it keeps the legacy-asset behaviour |
| `cover.png` | The poster PNG (§3 export size) | **Works** — a supplied `cover.jpg/.jpeg/.png/.webp` wins over fetched, AI-generated and procedural covers, for both origins; with `cover_kind` set (below) its bundle origin is recorded as `poster`. The publisher downscales an oversized supplied cover to the §3 cap when Pillow is available, and otherwise keeps the bytes and records a warning in the build report — a fat cover never fails the bundle |
| `poster.pptx` | The poster's editable source of record | Kept in the folder; the publisher does not copy it into the bundle |
| `podcast.mp3` | Unchanged rules (research: summary-style; briefing: the daily compilation) | — |

**Delivery signals (issue #49).** Two opt-in `content.json` fields declare the format;
both fail closed on unknown values, and deliveries without them publish exactly as before:

- `"body_format": "explainer_html"` — the folder's `article.html` is the two-part body
  (summary + detailed article, §2 + §2A). The publisher requires the `article.md` twin,
  caps the file at 1 MB (mirroring the article caps), and validates self-containment
  per §2.8: no script elements, no nested documents, and no external loads of any kind
  (resource attributes, `srcset`, CSS `url(...)` / `@import`, meta refresh) — inline
  CSS and data: URLs are fine, and `<a>` citations are reader-clicked links, not loads.
  A violation fails the publish. The bundle carries the page as `formats.explainer` (a
  distinct entry, never the legacy article slot); `formats.article` stays the markdown.
  Because validation guarantees a script-free, external-load-free document, the reader
  may inject it directly into the article page (scoped CSS) instead of framing it —
  and must do so, per §4's table, so the body reads as one continuous page.
  *(v2026-12-05.1 note: the ladder page is built and checked in the research kit,
  whose template carries the mode-switch script; the reader-delivered `article.html`
  for a research item is produced under the same explainer contract as before — the
  ladder governs the kit page and the markdown twin's structure. Reconciling the
  publisher's script-free validation with the template's inline mode script is an
  integration task of its own and is not claimed done by this version.)*
- `"cover_kind": "poster"` — the supplied cover is the §3 poster; the bundle records
  its cover origin as `poster` instead of `source`.

Production steps implied (operational, no code): research deliveries place `cover.png`
(and keep `poster.pptx`) in the delivery folder at build time; the briefing flow places
the day's `cover.png` into the `briefing-<date>/` folder before publishing (the runtime
`build_deliveries.py` currently writes only `article.md` + `content.json` there — a
cover step is part of the enablement tracked in issue #49).

## 5. QA for a visual-summary delivery

- **Structure:** the research package's existing layer-A checks still pass
  (`kit/check_report.py` where a kit page is also produced). Every KPI chip and the
  hero figure are traced to a claim ID in the poster's copy source; every charted
  value in the explainer equals its claim value.
  *(v2026-12-05.1: for ladder pages the checker additionally enforces §2B.7
  fail-closed; the fictional `fixture/verdict-ladder/` package in the repo passes
  it, and removing the verdict block from a copy of that fixture fails it.)*
- **Render:** the explainer HTML and the poster PNG are visually inspected at phone
  width before delivery: no overflow, no clipped text, no third-party branding, no
  day-precision timeline ticks, vendor figures badged with their basis.
- **Honesty:** QA states are recorded as before (`run.json` for research). A check
  that did not run is `not_run`.

## Changelog

- **v2026-12-05.1 — 2026-12-05:** Owner decision of 2026-12-05 (after reading three
  Verdict Ladder samples and approving the tightened length parameters): research
  reports adopt the Verdict Ladder as their default structure. New §2B specifies the
  five layers (verdict block with numeric confidence; five-cell structured brief;
  claim table rendered from the registry, classes extended with `single_source` and
  `conflict`, excerpts mandatory or explicitly marked absent; evidence layer =
  §2A with claim-sentence headings and a decorative-visual ban; methods & loss
  account), the presentation parameters (three reading modes, Standard default;
  claim-table top-N default view with expand-all; layers 4–5 collapsed by default)
  and the kit production contract (template marker + checker fail-closed rules).
  §3: the poster is demoted to a claim-table-derived navigation map / thumbnail
  (Pattern E) for research items — supersedes its "first visual / article view
  opens with it" role, the content-bearing required-element list and the copy
  budget; the frozen-numbers, editable-source, export-size and cover-style clauses
  stand. §2 item 1's research conclusion card is superseded by §2B.1–§2B.2; §2A is
  Layer 4. Daily Briefings are unchanged by this version (agenda-card mapping and
  the briefing poster stand). Existing reader items and reports are not
  retrofitted.
- **v2026-11-28.2 — 2026-11-28:** Owner correction of the same day: the research body is
  two parts on one continuous page — the §2 explainer as summary, then a new §2A
  detailed article (the full research content reorganized into an edited, illustrated
  reading article; facts only from the frozen package; `report.md` stays canonical).
  The poster is cover / quick preview only. §4 updated: `article.html` and `article.md`
  both carry the two-part structure, and the reader renders the HTML body by injecting
  the validated document into the article page under scoped CSS — the #49-era
  fixed-height sandboxed-iframe rendering (which replaced, and effectively hid, the
  full text) is superseded. All 25 research deliveries regenerated under this version.
- **v2026-11-28.1 — 2026-11-28:** Issue #49 integration landed on dev-main: the delivery
  signals (`body_format: "explainer_html"`, `cover_kind: "poster"`), the publisher's
  explainer validation and `formats.explainer` entry, the reader's sandboxed-iframe
  rendering with blocks fallback, the `poster` cover origin, and the cover size guard
  (downscale with Pillow, warn otherwise) are now specified in §4 as shipped.
- **v2026-11-27.1 — 2026-11-27:** Initial version. Owner decision of 2026-11-27 after the
  three-format trial on the speech-to-speech report: Archify-style conclusion-first
  explainer as the body plus a Paper2Poster-style one-page poster as the cover, for
  research reports and Daily Briefings. Integration tracked in issue #49.
