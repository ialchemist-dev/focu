# Page Builder Brief

Input: a frozen `<research_dir>/` (`mission.md`, `report.md`, `notes/sources-key.md`, `claims.json`,
`frozen.sha256`). Output: `<research_dir>/page/index.html`, `run.json`, optional
`addenda/addendum-N/`. Contract: [../README.md](../README.md).

1. Copy `docs/research-reports/kit/template.html` to `page/index.html` and fill it in. Keep it
   self-contained: inline CSS/JS, no external assets, no local paths. Keep the
   `data-focu-format="verdict-ladder"` marker on `<html>` — the checker enforces the
   Verdict Ladder (spec `visual-summary-format.md` §2B) fail-closed on marked pages.
2. Build the five layers in order. Layer 1 `#verdict`: verdict line, decision line
   (explicit "none" if no decision is asked), numeric confidence with range
   (`data-value` / `data-low` / `data-high`), what would change this. Layer 2 `#brief`:
   the five `data-cell` cells — question, answer, strongest evidence, strongest
   counter-evidence, not checked (never silently empty). Layer 3 `#claims`: the claim
   table rendered from claims.json (step 3). Layer 4 `#evidence`: the frozen report's
   sections under claim-sentence headings. Layer 5 `#methods`: methods, `#limits`
   (could-not-verify) and `#loss-account` — a per-layer account of what each layer
   omits, naming by claim ID any registered claim left out of the claim table, and
   disclosing format-layer judgements (e.g. per-claim confidence).
3. Use only facts in the frozen files. Keep each number's class visible
   (`data-claim` + `data-class`) and cite it (`a.cite` → `#src-S#`). Render the claim
   table from claims.json: one row per load-bearing claim with the registered excerpt
   (or `data-excerpt="absent"` + an explicit note when the registry has no quote —
   never invent one), its class and its confidence. Every number in the verdict line,
   the Answer cell and the Strongest-evidence cell must be a tabled claim value.
   Keep the presentation contract: three reading modes with Standard the default
   (`data-active="true"` on the standard control only), `data-top-n` on the claim
   table body, `data-default="collapsed"` on `#evidence` and `#methods`.
4. Need a fact the report lacks? Do **not** edit frozen files. Create `addenda/addendum-N/` with
   `report.md` (what and why), `sources-key.md` (new sources) and `claims.json`
   (`added_by: "builder"`). Otherwise show the gap under `#limits`.
5. Numeric charts use `<script type="application/json" data-chart>` with values equal to
   claims.json and a data-table fallback. Derived values need a `derived` claim with formula and
   inputs. Hand-drawn SVG only for non-numeric diagrams, or with claim IDs in the caption.
6. Mark cross-item narrative as `.synthesis`, cite what it connects, add nothing new.
7. Run `python3 docs/research-reports/kit/check_report.py <research_dir>` until it passes. Run
   `render_qa.mjs` if Playwright and a browser are available. Fix failures before handing off.
8. Write `run.json` honestly: tools actually used; `render` passed/failed only with an evidence
   path; `not_run` otherwise; semantic reviewer `same_worker` / `independent` / `none`; owner
   `pending`. Never claim semantic support or owner acceptance from automated checks.
