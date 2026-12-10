# 004: Tabular numerals only where columns need them

**Blocking status: REQUIRES-APPROVAL · TOUCHES-DS** (`pipeline/shared_style.css` body rule)

> **Decision before Step 1.** This may be a deliberate choice for a stats site.
>
> - **Route A (canon): scope it.** Remove tabular figures from `body` and apply them only to tables.
>   `redesign.css` already applies them to the score and stat cells that need column alignment. Prose,
>   headings and the big display numbers then use Poppins and Figtree's normal figures, which have tighter,
>   better-proportioned spacing (the "1" stops looking gappy).
> - **Route B: keep it site-wide.** Record the decision in `design/README.md` so future audits treat it
>   as an exception: "Numbers use tabular figures everywhere on the site, so columns of stats line up."
>
> Tradeoff: A matches the canon and improves number typography outside tables. However, any number
> column built with grid or flex rather than a `<table>` and missed below would lose its alignment. B
> changes nothing.
>
> **Route: A** (chosen by the owner, 10 Dec 2026)

## Problem

- **Canon TY-1**, "Plain font numerals in regular text" (interface topic, judgement, hard): regular text
  uses the font's ordinary numerals, not `tabular-nums`. Canon `public-2026.11.06-1`, checksum
  `2ff9cedd…ab78f`, source UNSLOP.
- Code at `origin/main` `b682b86`.

`pipeline/shared_style.css:27` (and its duplicate `pipeline/template.html:30` until plan 001 lands):
```css
body{background:var(--bg);color:var(--ink);font-family:var(--body);font-size:15px;line-height:1.5;transition:background-color .45s ease;font-variant-numeric:tabular-nums}
```
Rendered: `getComputedStyle(document.body).fontVariantNumeric` is `"tabular-nums"`, so it applies to all text.

Already scoped correctly: `.shr .sv` (`redesign.css:200`), `.lur .j` and `.lur .kg` (237, 240),
`.pbr .pv` (257), `.dv` (`shared_style.css:227`), and `.pvdn` and `table.mini .num` (`matchday.css:78, 98`).

## Target (Route A)

```css
/* shared_style.css:27 */
body{background:var(--bg);color:var(--ink);font-family:var(--body);font-size:15px;line-height:1.5;transition:background-color .45s ease}
/* redesign.css, new line after the body rule */
table{font-variant-numeric:tabular-nums}
```

## Steps

**Route A**
1. Execute after plan 001.
2. In `pipeline/shared_style.css` line 27, delete `;font-variant-numeric:tabular-nums` (keep the closing `}`).
3. In `pipeline/redesign.css`, directly after the line that starts with `body{font-family:var(--body);`, add
   `table{font-variant-numeric:tabular-nums}`.
4. Search `pipeline/matchday.js` and the `<script>` parts of `pipeline/template.html` for score or stat
   columns built with `display:grid` or `display:flex` (class names `.mdr`, `.mcbl`, `.fx`, `.nfc`). For
   each one whose numbers sit in a column above or below other numbers, add its number element's selector to the
   `table{…}` rule in Step 3 (for example `table,.mdr .sc{font-variant-numeric:tabular-nums}`). List
   what you added.

**Route B**
1. In `design/README.md`, under "## Charts and cards", add a numbered rule 8:
   `8. **Numbers use tabular figures everywhere on the site**, so columns of stats line up.`
2. No code change.

## Scope bounds

- Do not change fonts, sizes or weights.
- Do not remove any of the already-scoped `tabular-nums` rules listed above.

## Verification (Route A)

1. Rebuild before and after. Screenshot, at 1280px in light theme: a league table (clubs page), the
   head-to-head table, the Match Centre results list, and a team page's KPI tiles.
2. In tables, digits in each column still line up vertically (compare the right edges of scores).
3. In the Match Centre list, scores in consecutive rows still align. If any row's score column now
   wobbles, add that selector per Step 4 and re-check.
4. On the team page, "35.4%" renders with proportional figures (narrower "1"s).
