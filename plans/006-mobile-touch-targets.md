# 006: 44px touch targets in the mobile header

**Blocking status: REQUIRES-APPROVAL · TOUCHES-DS** (`pipeline/redesign.css` header controls)

> **Decision before Step 1.**
>
> - **Route A (recommended): taller buttons on touch screens.** Each header switch row becomes 44px tall
>   on phones, so the header grows by about 30px across its two rows. Simple and robust.
> - **Route B: invisible hit areas.** The buttons look the same, and a transparent `::after` extends each tap
>   area to 44px tall. However, the rows are only 14px apart, so the two rows' tap areas would overlap by
>   about 1px, which KR-3 also forbids, unless the row gap grows by 2px.
>
> Tradeoff: A costs vertical space at the top of every page on phones. B keeps the look but is fiddlier
> and still needs a 2px layout change.
>
> **Route: A** (chosen by the owner, 10 Dec 2026)

## Problem

- **Canon KR-3**, "Touch targets on touch screens" (interface topic, judgement, hard): at least 44×44px,
  with no overlapping hit areas. Canon `public-2026.11.06-1`, checksum `2ff9cedd…ab78f`, source UNSLOP.
- Code at `origin/main` `b682b86`.

`pipeline/redesign.css:50` and the phone override at `:58`:
```css
.seg2>*,.gsw button,.lgsw button{...;font:600 13.5px/1 var(--body);padding:8px 13px;...}
@media (max-width:560px){ ... .seg2>*{padding:8px 10px;font-size:13px} ... }
```
With `line-height:1`, a button is 13px + 2×8px = **29px tall** on phones. Those are the Men/Women and
International/Club/Sevens switches, the site's main navigation.

## Target

**Route A**
```css
@media (pointer:coarse){.seg2>*,.gsw button,.lgsw button{min-height:44px;display:inline-flex;align-items:center;justify-content:center}}
```
**Route B**
```css
@media (pointer:coarse){
  .seg2>*,.gsw button,.lgsw button{position:relative}
  .seg2>*::after,.gsw button::after,.lgsw button::after{content:"";position:absolute;left:0;right:0;top:-7.5px;bottom:-7.5px}
  .tb{row-gap:10px}
}
```

## Repo conventions

Phone overrides live in the `@media (max-width:560px){…}` block at `redesign.css:52–62`. Use
`(pointer:coarse)` instead, because KR-3 is about touch rather than width: a narrow desktop window does not need it.

## Steps

1. In `pipeline/redesign.css`, directly after the closing `}` of the `@media (max-width:560px){…}` block
   that starts at line 52, add the Target CSS for the chosen route.
2. Nothing else.

## Scope bounds

- Do not change the desktop (`pointer:fine`) layout.
- Do not change font sizes or horizontal padding.
- Other tap targets (chips, nav tabs, table rows) are not covered here. List any under 44px that you
  notice while verifying, for a follow-up.

## Verification

1. Rebuild. In Chrome DevTools device mode (iPhone 12, 390×844, touch on), read
   `getBoundingClientRect().height` of each `.seg2>*` button. Route A: ≥ 44. Route B: the button is still
   ~29, and its `::after` box (`getComputedStyle(el,'::after')`) adds up to ≥ 44.
2. Route B: check that no `::after` box overlaps the next row's (compare bottom and top values).
3. Screenshot the header at 390px before and after. Route A: taller switches and nothing else moved
   apart from the content being pushed down. Route B: identical apart from the 2px row gap.
4. At 1280px with a mouse, the header must be pixel-identical to before.
