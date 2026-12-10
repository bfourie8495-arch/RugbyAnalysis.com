# 008: Loosen the tracking on the lead KPI number

**Blocking status: none.** Low severity.

## Problem

- **Detector C-6** (orange): crushed letter-spacing on large text. Detector from unslop 1.0.3; canon
  `public-2026.11.06-1`, checksum `2ff9cedd…ab78f`.
- Code at `origin/main` `b682b86`.

`pipeline/redesign.css:117`
```css
.kpi.lead .v{font-size:52px;letter-spacing:-.045em;color:var(--ink)}
```
Rendered (team page, Argentina): "35.4%" at 52px with letter-spacing −2.34px. The decimal point is squeezed
between the 5 and the 4. It is still legible, but it is the tightest tracking on the site, and every other
display number uses −.03em.

## Target

```css
.kpi.lead .v{font-size:52px;letter-spacing:-.03em;color:var(--ink)}
```

## Repo conventions

Display text in `redesign.css` uses `letter-spacing:-.03em`: `h1` (line 83), `.rank .num` (line 91),
`.fact .v…` (line 129) and `.trT .n` (line 137).

## Steps

1. In `pipeline/redesign.css` line 117, change `letter-spacing:-.045em` to `letter-spacing:-.03em`.

## Scope bounds

- Only this one declaration. Do not change the size, weight or other numbers.

## Verification

1. Rebuild, open `#argentina`, and screenshot the "Win rate" tile at device scale before and after.
2. After: visible space on both sides of the decimal point; the number still fits on one line at 390px wide.
