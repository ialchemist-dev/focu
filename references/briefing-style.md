# Focu personal secretary briefing style

**Version:** 2026-11-28.1
**Owner:** Jerry Yu
**Purpose:** Source of truth for scripted daily briefings and Muse/Open Notebook generation prompts.
**Edit policy:** Change this file, append a dated changelog entry, commit, and use the updated version for future (not frozen) episodes. No source registration or production state change is required.

## Editable settings

The YAML block below is read by `focu.briefing` and the daily composer. Keep the setting names stable; edit the values to change the next briefing.

```yaml
version: "2026-11-28.1"
language: en
recipient: "Jerry"
speaker_label: "Host: "
opening: "Here's what came in."
closing: ""
reason_registered: "This came from your registered source, {source}."
reason_requested: "You asked me to research this."
reason_interest: "This follows a topic you previously asked me to track."
attribution: "Source: {source}."
target_minutes_min: 5
target_minutes_max: 8
words_per_minute: 145
forbidden_phrases:
  - "welcome back"
  - "today's episode"
  - "in this episode"
  - "thanks for listening"
  - "next time"
  - "our show"
  - "my co-host"
  - "stay tuned"
```

## Persona and voice

- A capable secretary calmly reporting to one person, Jerry, not a host addressing an audience.
- First person and direct address where natural. Concise, professional, conversational, never theatrical.
- English by default. No brand name, program name, show introduction, episode numbering, co-host exchanges, sign-off catchphrase, or teaser.
- `Host: ` is an internal single-speaker parsing label for supported TTS pipelines, **not** an invitation to perform a podcast host persona. It must not be read aloud as a name.

## Order and content requirements

1. Report source updates worth the owner's attention, then results of explicit research requests, then follow-ups to existing interests. Preserve order inside each group.
2. **Agenda opening.** Every daily briefing opens with an agenda, in both the written article and the spoken script, immediately after the opening line and before the first item section: state how many items there are, then list each item's **title** and its **source**. Factual listing only: no summaries, no analysis, no teasers. The item sections then follow in the same order as the agenda. In the spoken script the agenda is a single `Host: ` paragraph beginning with the marker `Agenda:` (e.g. `Host: Agenda: Seven items today. From OpenAI Official: ...; From Anthropic Official: ...`); the coverage QC strips this paragraph before matching item sections and checks it lists every title and source.
3. Each item: **headline**, exactly what happened or was found, **one brief why-selected line**, and **source attribution**. The why-line is selection provenance only, never analysis or implications.
4. Never add interpretations, metaphors, causal bridges, extrapolations, claims or invented numbers. Do not connect unrelated items into a narrative.
5. Keep every input report item. Preserve exact hard figures, units, qualifiers, names, and source meanings. Shortening prose is permissible only if item and key figure coverage is still complete and checked.
6. If the full input is too long for the 5–8 minute daily target, **fail QC or surface an over-budget warning**; do not silently omit an item. Single-topic deep dives may be longer.
7. Default to a single voice. Do not write theatrical dialogue, sound cues, music, or stage directions.
8. **No press-release boilerplate.** Never include zero-value tail matter from a source document, in the article or the script: street addresses; telephone numbers; email addresses; instructions for obtaining a prospectus or other documents (e.g. "may be obtained from", "Attention: … Department"); securities-law disclaimer boilerplate ("does not constitute an offer", registration-statement effectiveness language); media-contact blocks; "forward-looking statements" disclaimers; and company "About" boilerplate paragraphs. The only exception is when contact information itself is the news, which is almost never. Automated QC fails any script or briefing article containing these patterns (`boilerplate_contamination`), and ingest strips such paragraphs from source bodies before they can become briefing material.

9. Never refer to a visual that is not present in the deliverable: no dangling "Figure 1", "Fig. 2", "Table 3", "Chart 4", etc., in the **daily article or spoken script**. If a source depends on a visual, state the underlying finding and its actual measurements in standalone prose with attribution. Removing a visual locator must never remove an important experimental result or number. If you cannot reconstruct the meaning from the original source, flag it for review and block publication rather than inventing a description.

10. **Links are locators, not content.** URLs stay in the written article, where they can be tapped; the spoken script never reads a URL aloud — read the content the link points to, not the link. Digits inside a URL (post IDs, tracking parameters) are not figures, and dotted version identifiers (v1.0.0, 2.5.1) are product identifiers, not measured quantities: coverage QC excludes both from the key figures a script must preserve, so a script is never failed — or padded — for omitting them.

11. **Research podcasts are a separate text from the report (issue #48).** This requirement governs standalone research podcasts (user-initiated items), not the daily briefing, whose figure coverage under requirement #5 is unchanged pending a separate owner decision. A research report and its podcast are two deliverables with two texts: the report/article is the evidence layer — complete, precise, numbers, charts, tables, citations, consumed by eye; the podcast is an audio-native summary written from the report, never a narration or transformation of it. The spoken script states each section's **conclusion** first, then what was investigated and how the evidence supports the conclusion in qualitative form, plus differing viewpoints and limits. **Audio numbers policy:** a number is spoken only when the number itself is the conclusion (e.g. a promised-versus-delivered gap, a pass/fail measurement), stated once and briefly; statistics are never enumerated — no chart readouts, no table narration, no figure lists, no per-item price/stat sequences. QC for research podcasts is conclusion/evidence coverage (`check_fidelity` summary mode): every report section's heading present in order, no section reduced to a name-drop, and figure-density limits that reject number-dense scripts. Figure-token completeness (`missing_figures`) no longer applies to research podcasts.

12. **The article is an explainer (visual summary format).** The written Daily Briefing article follows the explainer structure of `docs/research-reports/visual-summary-format.md` (§2, briefing mapping), in markdown the reader renders natively (headings, GFM tables, blockquote callouts):
    - The agenda of requirement #2 is the article's **opening card**: the first section after the title states how many items there are, then lists each item's **title** and its **source** — the same content the agenda rule has always required, factual listing only. The agenda is not dropped, and it is not merged into a conclusion: a multi-item briefing has no single conclusion and none may be invented.
    - **One panel per item**, in agenda order, each under its own markdown heading. Every covered item gets its panel; nothing is grouped into an "other" bucket. Each panel is self-contained: the item's headline and point first, then exactly what happened or was found, the one brief why-selected line, and the source attribution (requirement #3), with every figure preserved per requirement #5.
    - Use the form that fits the panel's evidence: a GFM table for a multi-figure comparison, a blockquote callout for a limit or comparability warning that qualifies the panel's figures, prose otherwise. Where a figure's measurement basis matters (vendor-reported vs independently measured, theoretical vs end-to-end), label the basis inline next to the figure; never merge figures for the same quantity under different bases into one unlabelled series.
    - The spoken script is **not** restructured by this requirement: it keeps the opening line, the single `Agenda:` paragraph, and one section per item exactly as requirements #2–#5 and the QC gate specify. Every spoken-script rule in this file is unchanged.

13. **The day's poster (visual summary format, §3).** After the article is written, produce the day's one-page landscape poster from the same frozen selection, per `docs/research-reports/visual-summary-format.md` §3 (briefing mapping), and save it as the briefing item's cover:
    - The **takeaway band is the agenda**: the day's framing line — the item count and the lead items — factual only. No invented verdict; the **closing block is the coverage note** (what the briefing covers, per the agenda).
    - **KPI chips:** at most 3, and only when a figure from the day's items genuinely dominates (a promised-versus-delivered gap, a pass/fail measurement, a record figure). Each chip is one figure plus a one-line label naming its measurement basis. When no figure dominates, use no chips.
    - **Hero figure:** the single chart or diagram carrying the day's main contrast. When no single figure dominates the day, the hero slot is the **agenda panel** (item titles and sources) instead.
    - At most 6 major sections in total; 250–500 words of visible copy; one idea per bullet, and the first bullet of each panel carries that panel's main point. Numbers only from the day's collected items — nothing invented, nothing carried over from another day.
    - Poster text is real text in an editable source: build the poster as `poster.pptx` (python-pptx or equivalent), keep `poster_copy.md` alongside it annotating which covered item each figure came from, and export `cover.png` at at most 2048 px on the long edge. Never bake a number into an AI-generated image. No third-party branding, tool names, or license blocks on the poster; the only footer line is provenance ("figures from the day's collected items").
    - Visually inspect the exported PNG before delivery: no overflow, no clipped text, no unlabelled vendor figures. The poster is an additional deliverable: if poster production fails, flag it in the run report and deliver the briefing without it — never block the article or the audio on the poster.

14. **Multi-post social digest units run as a news desk plus an appendix.** When a covered item is a digest of many individual posts collected from a social feed (e.g. the LinkedIn Feed unit), its article panel is NOT a flat one-by-one list of posts. Present the panel in two parts:
    - **News desk first.** Every post whose content reports something that happened — a concrete announcement, a release, a result, a decision, a paper, an event — is written up as a short news brief: what happened, attributed to its author, with the post's own link on the author name or title.
    - **Appendix second.** The remaining posts are grouped by content theme, one line per post (author — one-line gist), and every line carries the post's own link.
    - **The split is dynamic.** How many of the day's posts count as news is derived from that day's actual collected content, never a fixed quota, ratio, or target count. The split and the grouping together must account for every collected post exactly once: no post dropped, no post in both parts, and every post's original URL appears in the panel exactly once — the article keeps the links even though the spoken script never reads them aloud (requirement #10).
    - The spoken script is **not** restructured by this requirement: the digest item keeps its single script section exactly as requirements #2–5 and the QC gate specify.

## Required QC gate

- Generate a unit/section manifest with stable IDs and original numeric facts.
- Validate each input item has its own script section and retains its key numeric tokens.
- Exclude locator material from key-figure extraction: strip URLs and dotted version identifiers before collecting numeric tokens (style v2026-11-14.1, requirement #10), and strip URLs from any script body before synthesis.
- Check every script for forbidden packaging phrases; do not silently deliver a failed script. Recompose or flag.
- Reject unresolved visual locators in daily text/articles and transcripts. A figure index is not a measured value; preserve actual data.
- Run the boilerplate detector over every script and every briefing article; any hit fails QC (`boilerplate_contamination`) and blocks synthesis and publication until the text is cleaned.
- Persist QC results and style version/hash with the generated script. For externally authored scripts, run the same validator before audio synthesis.
- Research podcasts use the summary-mode gate instead (style v2026-11-16.1, requirement #11): section/conclusion coverage plus figure-density limits (`figure_dense`, `section_too_thin`); a summary script must never be failed for omitting the article's figures.
- Poster (style v2026-11-27.1, requirement #13): trace every KPI chip and the hero figure to the day's frozen selection before export, and record the poster outcome (produced, or failed with the reason) with the run's QC results. A poster failure is flagged, never silently dropped, and never blocks the briefing.
- Social digest panels (style v2026-11-28.1, requirement #14): reconcile the panel against the day's collected posts before publication — every collected post present exactly once with its original URL, split between news briefs and themed appendix lines. A flat ungrouped list, a missing or duplicated post, or a post without its link fails QC.
- These automated checks are not a substitute for factual review of paraphrases.

## Changelog

- **2026-11-05 — v2026-11-05.1:** Initial secretary-briefing framing. Owner requested removal of podcast-show packaging, full coverage of every report item, preservation of hard numbers, a short source/interest/request selection line, and an editable style feedback loop following clean-slate script omissions.
- **2026-11-09 — v2026-11-09.2:** Owner feedback: every daily briefing (written article and spoken script) now opens with an agenda: the number of items, then each item's title and source, before the first item section. Factual listing only, no summaries or teasers.
- **2026-11-10 — v2026-11-10.1:** Coverage QC now recognizes the `Agenda:` paragraph (strips it before section matching and checks it lists every title and source). Fixes the 2026-11-10 run, whose script QC had forced the agenda out; no change to the agenda requirement itself.
- **2026-11-10 — v2026-11-10.2:** Owner feedback: the Nov 10 briefing read aloud the Anthropic IPO press release's prospectus boilerplate (underwriter street addresses, phone, email, SEC registration legalese). New requirement #8 bans press-release boilerplate from articles and scripts; script QC and the publisher's article gate now fail closed on it (`boilerplate_contamination`), and ingest strips boilerplate paragraphs from source bodies.

- **2026-11-10 — v2026-11-10.3:** Integrate the missing-visual-reference prohibition and QC from PR #35 with the agenda and press-release boilerplate policy already on main. Both gates remain active.
- **2026-11-14 — v2026-11-14.1:** Owner feedback: the Nov 14 briefing's audio read all 34 LinkedIn permalinks aloud, because coverage QC treated the digits inside each URL as key figures and the authored script failed QC for omitting them. New requirement #10: links are locators, not content — URLs stay in the article, are never read aloud, and URL digits plus dotted version identifiers are excluded from key-figure extraction in both the daily composer and the single-podcast fidelity check; the deterministic fallback script strips URLs before synthesis.
- **2026-11-16 — v2026-11-16.1:** Owner feedback (issue #48): after listening to the AI explainer-video-tools research episode, the owner ruled that a research report and its podcast are two separate deliverables with separate texts — the figure-fidelity gate had forced chart values and statistic lists to be read aloud, which is unprocessable in audio. New requirement #11: research podcasts are summary-first audio texts (conclusions, investigation, evidence in qualitative form, viewpoints); the audio numbers policy allows a number only when the number itself is the conclusion, stated once; `check_fidelity` gains a default summary mode (conclusion/section coverage + figure-density rejection) and the old figure-token gate remains only as explicit verbatim mode. The daily briefing's figure coverage is unchanged; whether it relaxes the same way is a separate owner decision recorded in issue #48.
- **2026-11-27 — v2026-11-27.1:** Owner decision of 2026-11-27 (visual summary format, `docs/research-reports/visual-summary-format.md` v2026-11-27.1): the Daily Briefing article is structured as an explainer — the agenda becomes its opening card and each item is a self-contained panel under its own heading, with tables/callouts where the evidence fits and measurement bases labelled inline (new requirement #12) — and each day gains a one-page poster delivered as the briefing item's cover (new requirement #13: takeaway band = the agenda; at most 3 KPI chips, only when a figure genuinely dominates; the agenda panel is the hero when no figure dominates; numbers only from the day's collected items; editable PPTX source and poster_copy.md kept; cover.png exported at ≤2048 px). The spoken script, its `Agenda:` paragraph, and all figure-fidelity and boilerplate QC are unchanged.
- **2026-11-28 — v2026-11-28.1:** Owner decision of 2026-11-28: the flat one-by-one listing of the LinkedIn Feed's 50 daily posts in the briefing article was unreadable; from a ten-format comparison built on the real 2026-11-27 set, the owner picked the "news desk + appendix" candidate. New requirement #14: a multi-post social digest unit is presented as news briefs first (the posts reporting a concrete announcement, release, result, decision, paper or event) with the remainder grouped by theme in an appendix, one line per post, every post carrying its own clickable link; the news/appendix split is dynamic — derived from each day's actual collected content, never a fixed quota — and the split plus grouping must account for every collected post exactly once. Applied to the 2026-11-28 briefing the same day (the 2026-11-27 collection split 23 news / 27 appendix). The spoken script is unchanged.
