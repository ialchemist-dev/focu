# Visual summary format: explainer body + poster cover

**Version:** v2026-11-28.2 (2026-11-28)
**Owner decision:** 2026-11-27 — research reports and Daily Briefings are delivered as a
conclusion-first explainer article with a one-page poster as the item's cover/summary image.
**Owner correction:** 2026-11-28 — a research item's body is NOT the explainer alone and
NOT three layers. It is ONE continuous reading page in two parts: (1) the conclusion-first
explainer as the summary, then (2) the detailed research as a reorganized, edited,
illustrated article (§2A). The poster is the cover / quick preview only. The #49-era
reader build violated this (the explainer replaced the full text inside a fixed-height
iframe); v2026-11-28.2 specifies the corrected structure and rendering.
**Status:** spec adopted. Reader/publisher integration (issue #49) landed on 2026-11-28;
§4 defines the shipped delivery contract. This spec changes no code, no job and
no other style file by itself.

**Applies to:** both delivery types — `user_initiated` research reports and
`daily_compilation` Daily Briefings.

**Extends:** [docs/research-reports/README.md](README.md) (the frozen-facts workflow:
mission → report.md + sources-key + claims.json → `frozen.sha256`) and, for briefings,
`references/briefing-style.md` (content rules, agenda, boilerplate ban). Where this spec and
`docs/cover-style.md` conflict for an item delivered under this format, this spec wins for
that item (§3, last bullet).

**Trial basis:** on 2026-11-26/27 the same frozen report (speech-to-speech models) was
rendered three ways — an Archify-style explainer page, a Paper2Poster-style one-page poster,
and an AntV infographic set. The owner picked the combination specified here: explainer as
the body, poster as the cover. Trial artifacts are owner-side and stay outside this repo,
per the workflow README.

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
  digits, and a baked-in figure cannot be checked or corrected (trial finding).
- **No third-party branding.** The deliverable carries no producing tool's name, logo,
  footer, theme chrome or license block. (The trial explainer shipped with its tool's
  brand footer and embedded notices; that must be stripped or configured off before
  delivery.)
- **Calm, not bait.** `docs/cover-style.md`'s rule above all others applies unchanged:
  visuals serve calm digestion, never engagement capture.

## 2. The explainer body — Part 1: the summary

**The combination rule (v2026-11-28.2).** For a research item, the poster (§3) is the
cover and quick preview; the body is one continuous page in two parts — this section's
explainer summary first, then the detailed article of §2A. Neither part is optional and
neither replaces the other: a reader who stops after Part 1 has the answer and its
grounds; a reader who continues gets the full research, edited for reading. (Briefings
keep their existing mapping — agenda card plus one panel per covered item in the
markdown body; §2A applies to research items.)

One explainer per item, structured as follows.

1. **Opening card, first.**
   - *Research:* the **conclusion card** — a one-paragraph answer to the mission question,
     then 3–5 cited reasons. Each reason carries at least one citation into the source
     registry. A reader who stops here has the answer and its grounds.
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

## 2A. The detailed article — Part 2 (research items)

Immediately after the summary, in the same document and the same continuous page, comes
the detailed part: the full research content, carried in full — not abridged to the
summary's selection.

1. **Reorganized and edited, not the raw report.** The detailed article is an edited
   reading article built from the frozen `report.md`: a clear section structure that
   follows the mission's research questions, prose edited for reading (transitions,
   signposting, dead weight removed), and the report's evidence presented in the form
   that fits — tables, charts and figures woven into the text where the summary could
   only point at them. It is not the old pre-format article text pasted back in, and it
   is not the raw report dump: the report's working apparatus (claim registers,
   freeze metadata, internal notes) stays in the package, not in the article.
2. **Facts only from the frozen package.** Reorganization and editing never add,
   alter, or silently drop a material fact. Every number equals its frozen claim
   value; measurement bases stay labelled (§2.4); citations from the report are
   preserved and resolve to the same numbered source list (§2.7). Known source
   defects (a truncated or thin source report, an internal inconsistency) are
   disclosed in a visible callout in the detailed part, exactly as in the summary.
3. **Canonical source unchanged.** The frozen `report.md` in the research package
   remains the canonical full text (§1). The detailed article is a reading edition of
   it; corrections follow the addenda rule, never a silent edit of the article alone.

## 3. The poster cover

One page, landscape, per item. The poster is the item's **cover image and first visual**:
it is what the card shows and what the article view opens with.

- **Required elements, in reading order:** title block; a takeaway band; at most 3 KPI
  chips; exactly one hero figure; supporting panels (at most 6 major sections in total);
  a closing block; a footer line.
  - *Takeaway band* — research: the one-sentence conclusion. Briefing: the day's framing
    line — the item count and the lead items, factual only.
  - *KPI chips* — each chip is one frozen figure plus a one-line label that names its
    measurement basis.
  - *Hero figure* — the single chart or diagram that carries the report's main contrast.
    Briefing exception: when no single figure dominates the day, the hero slot is the
    agenda panel (item titles and sources) instead.
  - *Closing block* — research: the verdict. Briefing: no invented verdict; the closing
    block is the coverage note (what the briefing covers, per the agenda).
  - *Footer line* — method, limits, and provenance ("figures from the frozen
    report / selection").
- **Copy budget.** 250–500 words of visible copy. One idea per bullet; the first bullet
  of each panel carries that panel's main point, so a reader who reads only first
  bullets still gets the whole argument.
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
  summary graphic whose text is the content, and is exempt from the no-text rule by
  design. The anti-bait rule (§1) is not exempted.

## 4. One delivery: files and current integration state

A delivery folder under this format carries:

| File | Role | State today |
|---|---|---|
| `content.json` | Unchanged (origin, podcast_mode, covered ids, …) | — |
| `article.md` | The two-part body in markdown form: the summary first (opening card as the first section, one section per panel, GFM tables), then the full detailed article (§2A). The permanent fallback twin of `article.html` — the two must carry the same content in the same order. For briefings it must keep passing the publisher's daily gates (`find_boilerplate`, `dangling_visual_refs`), which run on this file. | **Works** — the publisher turns it into `article_blocks`; the reader renders blocks natively whenever the HTML body is absent or cannot be injected |
| `article.html` | The two-part body (§2 + §2A) as one self-contained HTML document (§2.8). Never ship it without `article.md`. | **Works (issue #49; rendering corrected in v2026-11-28.2)** — with `body_format` set (below) the publisher validates it and publishes it as `formats.explainer`; the reader fetches the bundle-local document and injects its content into the article page under scoped CSS, so poster, summary and detailed article read as one continuous page — no iframe, no inner scrolling. The markdown blocks are the fallback when injection fails or no explainer exists. Without the flag it keeps the legacy-asset behaviour |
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
- **Render:** the explainer HTML and the poster PNG are visually inspected at phone
  width before delivery: no overflow, no clipped text, no third-party branding, no
  day-precision timeline ticks, vendor figures badged with their basis.
- **Honesty:** QA states are recorded as before (`run.json` for research). A check
  that did not run is `not_run`.

## Changelog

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
