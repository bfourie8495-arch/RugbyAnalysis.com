# app-001: Colours only from RaColors

**Blocking status: TOUCHES-DS** (`app/lib/theme.dart`, two new `RaColors` roles). No owner decision.

## Problem

- **Requirement fidelity:** `app/CLAUDE.md` says "Colours only from `RaColors` in `lib/theme.dart`." Canon US-001
  and US-004 (process, hard). The `clubs_screen` instance is also **canon XP-18**, "No gray text on colored
  backgrounds" (interface, judgement, hard): "On a colored background … text is white or black. To mute it,
  lower the opacity … never use a gray token or a gray hex value."
- Canon `public-2026.11.06-1`, checksum `2ff9cedd3abd8868acb8ea7c4fffa3b32cd6ed6971788ad3aca4a1a8d19ab78f`, source UNSLOP.
  The detector does not read Dart, so all of these are judgement findings, verified by reading the code.
- Code at `origin/main` `b682b86`.

| Where | Current | Why it's wrong |
|---|---|---|
| `lib/screens/clubs_screen.dart:159` | `color: Color(0xFFE6E9F0)` | Grey text on the league's colour band (XP-18) |
| `lib/screens/me_screen.dart:261` | `BoxDecoration(color: RaColors.ink, …)` | `ink` is the text role, used here as a cream fill |
| `lib/screens/me_screen.dart:272` | `color: Color(0xFF4A5873)` | Raw colour; the role exists: `RaColors.paperMuted` ("small words on cream") |
| `lib/screens/me_screen.dart:274` | `color: Color(0xFF24324B)` | Raw colour; the role exists: `RaColors.onGold`, the navy ink of the cream share card |
| `lib/widgets/stats.dart:27` | `const colours = [RaColors.gold, Color(0xFF3A4A66), RaColors.away];` | The "drawn" segment has no role |
| `lib/widgets/world_cup_strip.dart:48` | `side: const BorderSide(color: Color(0xFF2F4A78))` | The strip's edge has no role |

## Target

New roles in `RaColors`, keeping today's exact values (the drawn bar and the strip edge are real roles that
are missing, not one-off overrides):

```dart
static const draw = Color(0xFF3A4A66); // the drawn part of a won/drawn/lost bar
static const lineHi = Color(0xFF2F4A78); // the edge of a highlighted card (cardHi)
```

Uses:
```dart
// clubs_screen.dart:159
Text(l.how, style: TextStyle(fontSize: 13, color: Colors.white.withValues(alpha: 0.88), height: 1.4)),
// me_screen.dart:261
decoration: BoxDecoration(color: RaColors.paper, borderRadius: BorderRadius.circular(18)),
// me_screen.dart:272
const Text('RugbyAnalysis · Thursday evening', style: TextStyle(fontSize: 12, color: RaColors.paperMuted, fontWeight: FontWeight.w700)),
// me_screen.dart:274
Text(text.body, style: const TextStyle(fontSize: 13, color: RaColors.onGold)),
// stats.dart:27
const colours = [RaColors.gold, RaColors.draw, RaColors.away];
// world_cup_strip.dart:48
side: const BorderSide(color: RaColors.lineHi)),
```

## Repo conventions

`RaColors` in `lib/theme.dart`: one `static const` per role, with a short comment saying what it is for, e.g.
`static const track = Color(0xFF22365A); // empty part of a bar`. Put `draw` after `track`, and `lineHi`
after `line2`.

## Steps

1. In `app/lib/theme.dart`, add the two `static const` lines from Target, in the positions above.
2. Make the six replacements in the Target "Uses" block, exactly as written.
   - `clubs_screen.dart:159`: the `TextStyle` loses `const` because `withValues` is not constant. Keep the
     outer `Text(...)` non-const.
3. Run from `app/`: `flutter analyze` (no new warnings), then `flutter test` (all pass).

## Scope bounds

- **Do not touch** the fallback colours in `lib/models/feeds.dart` and `lib/models/clubs.dart`. The models are
  deliberately plain Dart with no Flutter (see the header comment in `feeds.dart`), so they cannot import `theme.dart`.
- Do not change `Colors.white` / `Colors.white12` on club colour bands: white on a colour is the canon's
  recommended treatment, and `app/CLAUDE.md` says club names are bold white.
- Do not change any other colour.

## Verification

1. `flutter analyze` and `flutter test` pass, as `app/CLAUDE.md` requires after every change.
2. `grep -rn -P "Color\(0x" app/lib --include=*.dart | grep -v -E "theme.dart|models/"` returns nothing.
3. Run the app (or `tool/store_screenshots_test.dart`) and screenshot: the Clubs tab with URC selected (the
   "how it works" line is now white at 88% and still readable on the band); Me with the alert preview (same
   cream card, navy text, darker meta line); a team's record bar (unchanged); the World Cup strip on Matchday
   (unchanged).
4. The only intended visual changes are the clubs "how it works" line (grey → translucent white) and the alert
   preview's two text colours. Everything else should be pixel-identical.
