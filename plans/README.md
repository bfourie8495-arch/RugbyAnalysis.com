# unslop plans: rugbyanalysis.com (website)

- **Audited:** 10 Dec 2026, against `origin/main` at `b682b86` (the local checkout was 198 commits behind; pull before executing).
- **Canon:** `public-2026.11.06-1`, checksum `2ff9cedd3abd8868acb8ea7c4fffa3b32cd6ed6971788ad3aca4a1a8d19ab78f`,
  read over MCP from `https://oleg.design/unslop/mcp` and verified by the routing helper. Topics: process, interface, copy
  (62,724 bytes, the full canon). All 56 canon rules are judgement rules; none have detector bindings.
- **Detector:** unslop 1.0.3, run on the source templates and stylesheets in `pipeline/` (not the generated `site/` files).
  133 raw findings.
- **House rules:** `design/README.md` and `design/tokens.json`. These are owner decisions and outrank the generic canon (US-001).

## Execution order

Design-system plans first, because the pages pull from those sources. Plans marked REQUIRES-APPROVAL need
the route written into the plan before they run.

| # | Plan | Severity | REQUIRES-APPROVAL | TOUCHES-DS | Status | Commit |
|---|---|---|---|---|---|---|
| 001 | [One source for the base CSS](001-one-source-for-base-css.md) | high | yes: clubs head-to-head layout | `shared_style.css`, `build.py` | done | e92f9a6 |
| 002 | [Brand colours as tokens](002-brand-colour-tokens.md) | medium | no | `redesign.css :root` | done | 6abfcc9 |
| 003 | [A type scale instead of 31 sizes](003-type-scale.md) | medium | yes: 12px or 13px floor | `redesign.css :root` | done (route B) | b08bd63 |
| 004 | [Tabular numerals only where needed](004-tabular-numerals-scope.md) | medium | yes: scope it, or keep as a house rule | `shared_style.css` body | done (route A) | 6be90ff, fix 44109fd |
| 005 | [Press feedback on buttons](005-press-feedback.md) | medium | no | `redesign.css` controls | done | 265204f |
| 006 | [44px touch targets in the mobile header](006-mobile-touch-targets.md) | medium | yes: taller header, or invisible hit areas | `redesign.css` controls | done (route A) | cca1be4 |
| 007 | [Legends and gridlines vs house rule 5](007-legends-and-gridlines.md) | high | yes: apply rule 5 to the site, or make an exception | `redesign.css` charts | part 1 done (gridlines); part 2 (legends) open | a2e41ba |
| 008 | [Lead KPI number tracking](008-lead-number-tracking.md) | low | no | — | done | 7959a93 |

Executed 10 Dec 2026 on branch `unslop-fixes`, one commit per plan (table above). `site/` is not rebuilt in these commits; the daily job rebuilds it. Run any new plan with `unslop execute plans/NNN-….md`. Each runs in its own git worktree and shows you the diff.

## Open decision without a plan

- **House rule 3, "Titles state the finding … never the topic ('Head to head')".** Partly done already: on a team page the first three chart titles are written from the data ("2020s: 38% won, in line with 36% overall"). The other 11 panel titles are topics, including "Head to head", the example the rule names. (The first audit pass said all titles were topics; that was read from the source template before the page script rewrites them.) Decide whether rule 3 covers the rest; if it does, run `unslop plan titles: <panel>` per panel.
- **Plan 007 part 2, legends.** Nine legends remain; each needs a direct-label design. Run `unslop plan legends: <panel>` per chart.

## Checked and found clean

- **Copy:** no placeholder or service text, no build or stage labels, dates go through `fmtDate`, "(source: Wikipedia
  match records)" notes are reader-facing citations (US-009 allows these), and model picks are labelled as
  estimates with their method and "not betting advice" (DEC-5, LK-01).
- **Icons:** one outline icon set in the navigation; no emoji used as interface icons (ST-1, ST-11). Flags are content.
- **Logo:** the real mark from `pipeline/logo/` (ST-13).
- **Case:** headings are sentence case. `redesign.css` sets `text-transform:none` on h1, h2 and eyebrows, and
  uppercase is kept as a defined tile-label system (ST-5, C-11, DEC-7).
- **Fonts:** Poppins (`--display`) for headings and big numbers, Figtree for body, as the house rules require.
- **Contrast:** `--muted` was already raised to 5.2:1 (11 Nov 2026) (DEC-6).
- **Hover:** the cards that lift on hover (`.nfc`, `.trT`) are buttons that open a team (KR-21).
- **Bento tiles** (border + tint + radius): the documented "Bento Tile Dashboard" style in `redesign.css`, so not
  DEC-2/DEC-3 slop (US-001).
- **Detector hits discarded on verification:** 31 DS-2a hits that are the token definitions themselves; yellow
  and red card colours (`.yc`, `.rcd`), which are content; `.tip` shadow and border (E-3/E-8), which `redesign.css`
  overrides at runtime; body 450ms background change (G-5), which is the whole-page team-colour change; hero
  radius 24px (E-5), the documented "one loud tile"; tracked caps on small labels (J-7); and tight
  segmented-button padding (J-3a), which `redesign.css` overrides.

## Not covered

- Generated `site/*.html` and `pipeline/{rugby,clubs,sevens}.html`. Findings are filed against the templates that generate them.
- Visual checks used the local, older `site/` build where noted. Re-check after pulling.

---

# The app (`app/`, Flutter)

Same canon and commit. **The unslop detector does not read Dart**, so every app finding is a judgement
finding, verified by reading the code. The app's contract is `app/CLAUDE.md` plus `design/README.md`.

| # | Plan | Severity | REQUIRES-APPROVAL | TOUCHES-DS | Status | Commit |
|---|---|---|---|---|---|---|
| app-001 | [Colours only from RaColors](app-001-colours-only-from-racolors.md) | medium | no | `theme.dart`: 2 new roles | done | 61c465e |
| app-002 | [44px tap target for "Unpin this match"](app-002-unpin-tap-target.md) | low | no | — | done | 4c0d9f6 |
| app-003 | [Text styles in the theme](app-003-text-styles-in-theme.md) | low | yes: labels only, labels + sizes, or leave | `theme.dart` | done (route A) | a9bbd1c |

Run app plans with `flutter analyze` and `flutter test` after each, as `app/CLAUDE.md` requires.

## App: checked and found clean

- **Design system:** one `RaColors` palette with named roles and comments, `displayStyle()`, Poppins and Figtree bundled
  and set in the theme; card decoration is shared (`cardDecoration`).
- **Gold rationing, house rules 1, 2, 7:** gold text on cream uses `RaColors.goldInk`, and the share card
  follows the post style. The contract is documented and tested.
- **Titles state the finding (house rule 3):** written from the data and pinned by `test/story_lines_test.dart`.
- **Icons:** one Material set. Navigation uses outlined icons, filled when selected (the M3 state pattern KR-11 allows).
- **Emoji:** flags only, which are content (ST-11). The "♡" in "Tap ♡ to choose your team" is text pointing at the heart button.
- **No gradients, glow or decorative shadows** (DEC-4, DEC-9); no monospace (KR-19); no tabular figures (TY-1).
- **Copy:** no placeholders or build labels; ISO dates appear only in sort keys, never on screen (KR-20, XP-33, XP-34).
- **Tap targets:** deliberately 44–48px everywhere except the one in app-002.
- **Press feedback:** Material ink ripples, the platform convention on Android (KR-10 does not override a platform convention, per US-001).
- **Discarded on verification:** raw fallback colours in `lib/models/feeds.dart` and `clubs.dart`. The models are
  deliberately Flutter-free so tests can read them, so they cannot import the theme.

## App: not covered

- Screen-by-screen icon weight (KR-11) and edge spacing (ST-3) need the app running; not checked.
- `app/web/`, `app/functions/` (Python, no UI) and the store listing text.
- The clickable prototype in `app-prototype/` (local only, superseded by `app/`).
