# 003: A type scale instead of 31 font sizes

**Blocking status: REQUIRES-APPROVAL · TOUCHES-DS** (`pipeline/redesign.css` `:root`)

> **Decision before Step 1.** Collapsing sizes changes how dense text looks, so you choose the floor.
>
> - **Route A: collapse only.** Half-pixel steps merge into their neighbours (12.5 → 12, 13.5 → 13 …).
>   The smallest reading size stays 12px. Text changes by at most half a pixel and line breaks barely move.
> - **Route B: collapse and raise the floor (recommended).** As Route A, but 12px and 12.5px text goes to
>   13px. Hints, notes, table meta and match rows get easier to read, which suits house rule
>   "Readable by everyone". Some dense rows (match centre, lineups) get slightly longer and may wrap
>   sooner on phones.
>
> Uppercase tile labels stay at 11px in both routes. They are a defined label system in `redesign.css`.
>
> **Route: B** (chosen by the owner, 10 Dec 2026)

## Problem

- **Detector J-5** (orange): body text below 14px, 73 hits across `shared_style.css`, `template.html`,
  `matchday.css`, `redesign.css`, `clubs_template.html` and `sevens_template.html`. Detector from unslop 1.0.3;
  canon `public-2026.11.06-1`, checksum `2ff9cedd…ab78f`. Process canon US-004 (hard) applies to the fix.
- Verification found that the real issue is not that text is small. Size is set one declaration at a time:
  the CSS uses **31 distinct pixel sizes** and has no size tokens. Between 10.5px and 15.5px alone there are
  11 sizes (10.5, 11, 11.5, 12, 12.5, 13, 13.5, 14, 14.5, 15, 15.5). The rendered Match Centre screen alone
  shows 12, 12.5, 13, 13.5, 14, 15 and 15.5px.

Example, `pipeline/matchday.css`:
```css
.mchd{font-size:13px}   .mdr{font-size:12.5px}   .mcbl{font-size:12px}
```

## Target

Tokens in `redesign.css` `:root`:
```css
--fs-2xs:11px;--fs-xs:12px;--fs-sm:13px;--fs-md:14px;--fs-base:15px;
```
Mapping from the current value to the token, applied to `font-size:` and to the size inside `font:` shorthands:

| Current | Route A | Route B |
|---|---|---|
| 10.5px, 11px, 11.5px | `var(--fs-2xs)` | `var(--fs-2xs)` |
| 12px, 12.5px | `var(--fs-xs)` | `var(--fs-sm)` |
| 13px, 13.5px | `var(--fs-sm)` | `var(--fs-sm)` |
| 14px, 14.5px | `var(--fs-md)` | `var(--fs-md)` |
| 15px, 15.5px | `var(--fs-base)` | `var(--fs-base)` |

Sizes of 10px and below (SVG chart text and badges) and 16px and above (headings and display numbers)
are **out of scope** and stay as they are.

## Repo conventions

Tokens sit in `redesign.css` `:root` (lines 8–22), for example `--r-tile:20px;--r-ctl:12px;--r-sm:8px;--gut:14px;`.
Use them the same way radii are used, for example `border-radius:var(--r-ctl)`.

## Steps

1. Execute **after** plan 001, so `template.html` no longer has its own copy of the base CSS.
2. In `pipeline/redesign.css`, directly after the `--ease:` line in `:root`, add the five `--fs-*`
   tokens from Target on one line.
3. In each of `pipeline/shared_style.css`, `pipeline/redesign.css`, `pipeline/matchday.css`, and the
   `<style>` blocks of `pipeline/template.html`, `pipeline/clubs_template.html` and
   `pipeline/sevens_template.html`, replace every in-scope size using the mapping for the chosen route:
   - `font-size:12.5px` → `font-size:var(--fs-xs)` (Route A), and so on.
   - In a shorthand, replace only the size: `font:600 11px/1.2 var(--body)` → `font:600 var(--fs-2xs)/1.2 var(--body)`.
   - Leave `!important` and everything else in the declaration as it is.
4. Do not change sizes inside JavaScript template strings or `style="..."` attributes. List any you find
   in the plan's README entry for a follow-up.
5. Run `grep -n -o -E "(font-size:|font:[0-9]+ )(10\.5|11|11\.5|12|12\.5|13|13\.5|14|14\.5|15|15\.5)px"`
   over the six files. It must return nothing.

## Scope bounds

- Do not touch line-height, weight, letter-spacing or colour.
- Do not change sizes outside the 10.5–15.5px range.
- Do not add more tokens than the five above.

## Verification

1. Rebuild before and after, then screenshot these at 1280px and 390px, in light and dark themes: the
   Match Centre, one team page (Argentina), Head to head, the clubs page and the sevens page.
2. Compare the pairs. Route A: no line should wrap differently except where text was at a .5px size.
   Route B: check that the match rows (`.mdr`) and lineups (`.lur`) still fit on one line at 390px. If a
   row wraps, report it with a screenshot and do not adjust spacing.
3. In the rendered page, count the distinct computed font sizes on the Match Centre: there should be at
   most 5 under 16px.
4. Uncovered: charts (SVG text, out of scope), and app pages (`app/`, not part of this site).
