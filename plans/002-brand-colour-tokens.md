# 002: Brand colours as tokens

**Blocking status: TOUCHES-DS** (`pipeline/redesign.css` `:root`). No owner decision needed: the values and
names come from `design/tokens.json`, which you already decided.

## Problem

- **Detector DS-2a** (red): hardcoded value in a file that already uses design tokens. Detector version
  from unslop 1.0.3; canon `public-2026.11.06-1`, checksum `2ff9cedd…ab78f`. Process canon US-004
  (judgement, hard) applies to the fix.
- Code at `origin/main` `b682b86`.

`design/tokens.json` says "no code reads this file yet". The brand palette is pasted as raw hex into
`pipeline/matchday.css`:

```css
/* matchday.css:25 */ .mcbar{...;background:#B9BDC7;margin-top:6px}
/* matchday.css:26 */ .mcbar i{display:block;background:#C9A24B;border-right:2px solid var(--card)}
/* matchday.css:27 */ .mcbar.aw{background:#C9A24B}.mcbar.aw i{background:#B9BDC7}
/* matchday.css:90 */ .mcapp{...;background:#10213A;color:#F4EFE4;...}
/* matchday.css:91 */ .mcapp:before{...;background:#C9A24B}
```

## Target

Six tokens in `redesign.css` `:root`, named after `design/tokens.json`:

| Token | Value | tokens.json key |
|---|---|---|
| `--navy` | `#10213A` | `color.navy` |
| `--gold` | `#C9A24B` | `color.gold` |
| `--gold-text` | `#85601B` | `color.goldText` |
| `--cream` | `#F4EFE4` | `color.cream` |
| `--grey` | `#B9BDC7` | `color.grey` |
| `--grey-on-navy` | `#66748A` | `color.greyOnNavy` |

None of these names exist anywhere in `pipeline/` today, so there are no collisions.

## Repo conventions

Tokens live in `pipeline/redesign.css` `:root` (lines 8–22), one group per line, for example
`  --indigo:#4B5BFF;--ok:#12B981;--warn:#FF8A3D;`. Brand colours do not change in dark mode, so add them
to `:root` only, not to the two dark-mode blocks.

## Steps

1. In `pipeline/redesign.css`, directly after the line `  --ease:cubic-bezier(.2,.7,.2,1);` (line 21), add:
   ```css
     /* brand, from design/tokens.json */
     --navy:#10213A;--gold:#C9A24B;--gold-text:#85601B;--cream:#F4EFE4;--grey:#B9BDC7;--grey-on-navy:#66748A;
   ```
2. In `pipeline/matchday.css`, replace exactly these five values:
   - line 25: `background:#B9BDC7` → `background:var(--grey)`
   - line 26: `background:#C9A24B` → `background:var(--gold)`
   - line 27: `.mcbar.aw{background:#C9A24B}.mcbar.aw i{background:#B9BDC7}` →
     `.mcbar.aw{background:var(--gold)}.mcbar.aw i{background:var(--grey)}`
   - line 90: `background:#10213A;color:#F4EFE4` → `background:var(--navy);color:var(--cream)`
   - line 91: `background:#C9A24B` → `background:var(--gold)`
3. In `design/README.md`, change the sentence "Nothing reads it yet; it is the one place to check a value."
   to "The website reads these as CSS variables in `pipeline/redesign.css` (`--navy`, `--gold`, …); change
   a value in both places."
4. In `design/tokens.json`, change `"note"` to
   `"Written as one word everywhere. Mirrored as CSS variables in pipeline/redesign.css."`

## Scope bounds

- Do not change `template.html:834` (`const OVERVIEW={...p:"#10213A"...}`). It is a team palette in JS data,
  in the same format as every other team's, and it feeds `--p`/`--s` at runtime.
- Do not recolour anything. Every rendered colour must stay identical.

## Verification

1. Rebuild (`cd pipeline && python build_all.py`) before and after the change.
2. In the rendered Match Centre (light theme and dark theme separately), read the computed
   `background-color` of `.mcbar`, `.mcbar i` and `.mcapp`, and `color` of `.mcapp`. They must equal
   `rgb(185,189,199)`, `rgb(201,162,75)`, `rgb(16,33,58)` and `rgb(244,239,228)` in both themes.
3. Screenshot a fixture card with a pick bar, before and after. They should be pixel-identical.
4. `grep -n -i -E "#(10213A|C9A24B|F4EFE4|B9BDC7)" pipeline/matchday.css` returns nothing.
