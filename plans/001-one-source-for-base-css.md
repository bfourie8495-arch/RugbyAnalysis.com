# 001: One source for the base CSS

**Blocking status: REQUIRES-APPROVAL · TOUCHES-DS**

> **Decision before Step 1.** The two copies of the base CSS have drifted on the head-to-head table.
> Merging them changes the **clubs** page's head-to-head table one way or the other.
>
> - **Route A (recommended): adopt the main page's newer rules everywhere.** On the clubs page the
>   bar column narrows from 34% to 26%, the opponent column gets a fixed 38% with ellipsis, number
>   cells get 6px left padding, and on phones (≤560px) the bar column is hidden. This matches the
>   main site.
> - **Route B: keep the clubs page as it is.** Same merge, plus a page-scoped override in
>   `clubs_template.html` that restores `.h2h .barcell{width:34%}` and undoes the mobile hiding.
>
> Tradeoff: A gives one head-to-head layout across the site. B changes nothing visible but keeps a
> deliberate fork that someone has to remember.
>
> **Route: A** (chosen by the owner, 10 Dec 2026)

## Problem

- **Finding:** design-system source duplicated and drifting (process canon US-004, "Fix systemic issues
  at the design-system source"; hard). Severity: **high**.
- Canon `public-2026.11.06-1`, checksum `2ff9cedd3abd8868acb8ea7c4fffa3b32cd6ed6971788ad3aca4a1a8d19ab78f`,
  source UNSLOP. Status: judgement, verified by line comparison.
- Code at `origin/main` `b682b86` (10 Dec 2026). If line numbers have moved, find the quoted text.

`pipeline/template.html` lines 5–383 hold an inline copy of the base CSS. `pipeline/shared_style.css`
(379 lines) holds the same CSS for the clubs and sevens pages, which `build_site.py` injects via `__CSS__`.
361 of 362 distinct lines are identical. The two differences:

`pipeline/shared_style.css:116`
```css
.h2h .barcell{width:34%}
```
`pipeline/template.html:121`
```css
.h2h .barcell{width:26%}.h2h td.num,.h2h th.num{padding-left:6px}.h2h td:first-child{max-width:0;width:38%}.h2h .opp{overflow:hidden;text-overflow:ellipsis}.h2h .opp img{flex:none}@media(max-width:560px){.h2h .barcell{display:none}.h2h td:first-child{width:auto;max-width:none}}#pvSheetWrap[hidden]+.panel{grid-column:1/-1}
```
`pipeline/template.html:79` (comment only, not in shared)
```css
/* team page: three headline numbers, the rest one tap away */
```

Every base-CSS fix must currently be made twice, and that has already been missed once.

## Target

`shared_style.css` is the only base-CSS source. `template.html` holds the placeholder `__CSS__` where the
inline block was, and `build.py` injects it the same way `build_site.py` already does for clubs and sevens.

## Repo conventions

Follow `pipeline/build_site.py:14`, which already does this for the clubs page:
```python
t=t.replace('/*__REDESIGN__*/',open(P+'redesign.css').read()).replace('__CSS__',open(P+'shared_style.css').read())...
```
`template.html` keeps its other placeholders (`/*__REDESIGN__*/`, `/*__MATCHDAY_CSS__*/`) as they are.

## Steps

1. In `pipeline/shared_style.css`, replace the whole of line 116 (`.h2h .barcell{width:34%}`) with the
   full text of `pipeline/template.html` line 121, copied exactly.
2. In `pipeline/shared_style.css`, insert the comment line
   `/* team page: three headline numbers, the rest one tap away */` at the position that corresponds
   to `template.html:79`, directly before the line that matches `template.html:80`.
3. **Route B only:** in `pipeline/clubs_template.html`, inside its `<style>` block directly after the
   line `__CSS__`, add:
   `.h2h .barcell{width:34%}.h2h td:first-child{max-width:none;width:auto}@media(max-width:560px){.h2h .barcell{display:table-cell}}`
4. Check that the two copies are now identical: lines 5–383 of `template.html` must equal
   `shared_style.css` line for line (ignore line endings). If not, stop and report the differing lines.
5. In `pipeline/template.html`, replace lines 5–383 (from `:root{` through the line before
   `/*__REDESIGN__*/`) with the single line `__CSS__`. Line 4 `<style>` and the `/*__REDESIGN__*/`,
   `/*__MATCHDAY_CSS__*/` and `</style>` lines stay.
6. In `pipeline/build.py`, directly before the line
   `s=s.replace('/*__REDESIGN__*/',open('redesign.css').read())`, add:
   `s=s.replace('__CSS__',open('shared_style.css').read())`

## Scope bounds

- Do not edit `redesign.css`, `matchday.css` or any rule's values (apart from the Route B override).
- Do not reorder rules in `shared_style.css`, because the cascade order matters.
- Do not touch the dead base tokens in `:root` that `redesign.css` overrides. That cleanup is separate.
- Do not commit the rebuilt `site/` files unless the owner asks. The daily job rebuilds them.

## Verification

1. **Before** any edit: `cd pipeline && python build_all.py`, then copy `site/index.html`,
   `site/clubs.html` and `site/sevens.html` to a temp folder.
2. After Step 6, rebuild the same way.
3. `site/index.html` must be **byte-identical** to the copy (the CSS text is the same, only its source moved).
4. `site/sevens.html` must be byte-identical too (it has no `.h2h`).
5. `site/clubs.html`: the only difference must be in the `.h2h` rules (Route A), or no difference (Route B).
6. Render the clubs head-to-head table at 1280px and 390px wide and screenshot both. Route A: the bar
   column is narrower on desktop and gone on mobile. Route B: unchanged from the "before" build.
7. Uncovered: nothing visual changes on the main or sevens pages, so a byte comparison covers them.
