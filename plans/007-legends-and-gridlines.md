# 007: Charts: legends and gridlines vs house rule 5

**Blocking status: REQUIRES-APPROVAL · TOUCHES-DS** (`pipeline/redesign.css` chart styles)

> **Decision before Step 1.** `design/README.md` rule 5 says "**Label values directly.** No legends, no
> background gridlines." Rule 1 has an explicit "Exception, the website"; rule 5 does not. So as written,
> it applies to the site, but the site's charts were built before the rule. Choose:
>
> - **Route A: apply rule 5 to the site.** Part 1 (below) hides gridlines everywhere with one CSS line.
>   Part 2 replaces the nine legends with direct labels, chart by chart. That is design work, so this plan
>   only inventories it: run `unslop plan <chart>` per chart once you approve.
> - **Route B: make the site an exception.** Add to rule 5 in `design/README.md`:
>   "**Exception, the website:** interactive charts keep a legend and light gridlines, because the reader
>   switches teams and series." No code change.
> - **Route C: gridlines only.** Do Part 1 now and record a legend exception as in Route B.
>
> **Route: A, Part 1 now; Part 2 (legends) planned later** (chosen by the owner, 10 Dec 2026)

## Problem

- **Requirement fidelity:** a deviation from your own house rule 5 (`design/README.md`, "Charts and cards",
  decided with the 11 Nov 2026 accessibility pass). Under canon US-001 ("Explicit requirements outrank generic
  style lists", hard) and US-008, an owner decision outranks every generic rule. Severity: **high**.
- Canon `public-2026.11.06-1`, checksum `2ff9cedd…ab78f`, source UNSLOP. Status: judgement, verified in code.
- Code at `origin/main` `b682b86`.

**Gridlines:** 6 charts draw `<line class="gl">` background gridlines, at `template.html:929, 1010, 1127,
1271, 1292, 1467`. They are styled at `redesign.css:174`:
```css
svg .gl{stroke:var(--grid);stroke-width:1}
```
**Legends:** 9, all built from `<div class="legend">`:

| Where | Chart (panel title) | Legend entries |
|---|---|---|
| `template.html:565` | How scoring has changed | Points per Test |
| `template.html:617` | Size by position | (filled by JS, `#plLegend`) |
| `template.html:623` | Is the game getting bigger? | Forwards (per player), Backs (per player) |
| `template.html:640` | Record by decade | Won, Drawn, Lost |
| `template.html:689` | Attack and defence | This team, Opponents |
| `template.html:697` | Set piece and discipline | This team, Opponents |
| `template.html:706` | Squad profile | This team, Opponents |
| `matchday.js:155` | Head to head: results by decade | {A} won, Drawn, … |
| `matchday.js:170` | Head to head: winning margins | {A} won (bar height = margin …), … |

## Part 1: gridlines (Routes A and C)

1. In `pipeline/redesign.css` line 174, change `svg .gl{stroke:var(--grid);stroke-width:1}` to
   `svg .gl{display:none}`.
2. Leave the axis tick **labels** alone. They are separate `<text>` elements and stay.

Fixing this at the shared style (US-004) means one line covers all six charts, and it is reversible.

## Part 2: legends (Route A only)

Not executable from this plan. Each chart needs its own direct-label design (for example, label the end of
each line, write "Won / Drawn / Lost" inside or beside the decade bars). After approval, run
`unslop plan legends: <panel title>` once per row of the table above.

## Route B / C, wording

Add the exception sentence from the decision box to the end of rule 5 in `design/README.md`, worded as
for the route chosen (B: legends and gridlines; C: legends only).

## Scope bounds

- Do not delete the `<line class="gl">` markup in this plan. Hiding it at the style keeps the change to one line.
- Do not touch the app's charts (`app/`).
- Table row rules that use `var(--grid)` (for example `td{border-bottom:1px solid var(--grid)}`) are
  table rules, not chart gridlines. Leave them.

## Verification (Part 1)

1. Rebuild. Open a team page and screenshot each of the six charts listed above, light and dark, before
   and after.
2. After: no horizontal background lines; axis numbers still present; bars and lines unchanged.
3. Check that each chart is still readable without gridlines. If one depends on them (for example values
   are read off the axis with nothing labelled), report it and recommend Part 2 for that chart.
