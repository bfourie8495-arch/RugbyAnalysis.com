# 005: Press feedback on buttons

**Blocking status: TOUCHES-DS** (`pipeline/redesign.css`, the shared control styles). No owner decision.

## Problem

- **Canon KR-10**, "Press feedback scales to exactly 0.96" (interface topic, judgement, hard): "A pressed
  button responds with scale(0.96); no feedback and a deeper squeeze are both findings." Canon
  `public-2026.11.06-1`, checksum `2ff9cedd…ab78f`, source UNSLOP (credit: Jakub Krehel).
- Code at `origin/main` `b682b86`.

No `:active` rule exists anywhere: `grep -c ":active"` over `shared_style.css`, `redesign.css`,
`matchday.css` and `template.html` gives 0 in each. The segmented controls in the header (Men/Women,
International/Club/Sevens, the league switch) and the chips give no feedback when pressed.

`pipeline/redesign.css:50`
```css
.seg2>*,.gsw button,.lgsw button{border-radius:9px;font:600 13.5px/1 var(--body);padding:8px 13px;transition:background-color .2s,color .2s}
```

## Target

```css
.seg2>*,.gsw button,.lgsw button{border-radius:9px;font:600 13.5px/1 var(--body);padding:8px 13px;transition:background-color .2s,color .2s,transform .12s var(--ease)}
.seg2>*:active,.gsw button:active,.lgsw button:active,.chip:active{transform:scale(.96)}
```
120ms falls in the canon's direct-feedback range (KR-16: 100–160ms). `--ease` is the repo's existing easing token.

## Repo conventions

Motion uses the `--ease` token (`redesign.css:21`), for example
`.nfc,.trT,.tro{transition:transform .22s var(--ease),…}` at `redesign.css:142`. Reduced motion is
handled per feature in `redesign.css:182`:
`@media (prefers-reduced-motion:reduce){.nfc:hover,.trT:hover{transform:none}}`.

## Steps

1. In `pipeline/redesign.css` line 50, change `transition:background-color .2s,color .2s}` to
   `transition:background-color .2s,color .2s,transform .12s var(--ease)}`.
2. Directly after line 51 (the `[aria-pressed="true"]` rule), add:
   `.seg2>*:active,.gsw button:active,.lgsw button:active,.chip:active{transform:scale(.96)}`
3. `.chip` already has `transition:…transform .15s` in the base CSS; leave it.
4. In `pipeline/redesign.css` line 182, extend the selector list so pressing does not scale under reduced
   motion. Change it to:
   `@media (prefers-reduced-motion:reduce){.nfc:hover,.trT:hover,.seg2>*:active,.gsw button:active,.lgsw button:active,.chip:active{transform:none}}`

## Scope bounds

- Do not add `:active` to the large team cards (`.nfc`, `.trT`). They already move on hover
  (`translateY(-2px) scale(1.01)`), and combining the two is a separate design question.
- Do not change hover styles, colours or sizes.
- Reduced motion is covered by Step 4. Do not add a new `prefers-reduced-motion` block.

## Verification

1. Rebuild and open the site at 1280px. Press and hold "Women" in the header: it shrinks slightly and
   springs back on release. Screenshot it mid-press (CDP: dispatch `mousePressed` without `mouseReleased`).
2. Computed `transform` while pressed is `matrix(0.96, 0, 0, 0.96, 0, 0)`.
3. The neighbouring buttons do not move (scale does not affect layout).
4. Repeat on a phone viewport (390px) with touch emulation.
