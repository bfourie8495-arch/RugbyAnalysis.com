# app-003: Text styles in the theme, including one caps label style

**Blocking status: REQUIRES-APPROVAL · TOUCHES-DS** (`app/lib/theme.dart`)

> **Decision before Step 1.**
>
> - **Route A (recommended): labels only.** Define one caps label style in `theme.dart` and use it for all 16
>   uppercase labels. Today they use 7 different letter-spacings (0.5 to 1.6) at 10 or 11px. Small, visible
>   tidy-up; about 16 call sites.
> - **Route B: labels plus size roles.** Route A, plus replace the 158 literal `fontSize:` values with named
>   roles. The app uses every whole size from 10 to 20, so this also merges 17 into 18 and 19 into 20. Bigger
>   change across most screens; every screen needs a visual check.
> - **Route C: leave it.** Record in `app/CLAUDE.md` that sizes and labels are set per widget.
>
> **Route: A** (chosen by the owner, 10 Dec 2026)

## Problem

- **Canon ST-5**, "Sentence case by default" (interface, judgement, soft): "Title Case and letter-spaced capitals
  are allowed only where the brand or design system defines them as a style." The app's caps labels are a real
  pattern, but `theme.dart` never defines it, so each widget picks its own tracking. Also **US-004** (process,
  hard) for the fix location. Canon `public-2026.11.06-1`, checksum `2ff9cedd…ab78f`. Judgement; the detector
  does not read Dart.
- Code at `origin/main` `b682b86`.

Uppercase labels (`.toUpperCase()` with a small tracked style), for example:
```dart
// clubs_screen.dart:148-149
Text('${l.season} · ${l.where}'.toUpperCase(),
    style: TextStyle(fontSize: 11, fontWeight: FontWeight.w800, letterSpacing: 0.8, color: l.light)),
// chat_widgets.dart:128-131
Text(['WATCHING', …].join(' · '), …,
    style: const TextStyle(fontSize: 11, fontWeight: FontWeight.w800, letterSpacing: 0.8, color: RaColors.gold)),
// world_cup_strip.dart:65
Text(bigLabel.toUpperCase(), style: const TextStyle(fontSize: 10, fontWeight: FontWeight.w70…
```
Letter-spacing in use: 0.5 (×2), 0.6 (×4), 0.8 (×2), 1 (×2), 1.1 (×2), 1.2 (×6), 1.6 (×2).
Font sizes in use: 10 (6), 11 (29), 12 (80), 13 (34), 14 (6), 15 (13), 16 (4), 17 (2), 18 (11), 19 (2),
20 (7), 22 (8), 24 (3), 26 (5), 28 (1), 30 (2), 42 (1), 104 (1), with 158 literal `fontSize:` values in all.
The theme's `textTheme` (`bodySmall` 12, `bodyMedium` 14 …) is almost never used.

## Target

**Route A**, in `app/lib/theme.dart`, next to `displayStyle`:
```dart
/// Small capitals label (eyebrows, "WATCHING", stat headers). Call .toUpperCase() on the text.
TextStyle capsLabel({Color color = RaColors.faint, double size = 11}) =>
    TextStyle(fontFamily: body, fontSize: size, fontWeight: FontWeight.w800, letterSpacing: 0.8, color: color);
```
0.8 is the middle of today's range, and what the clubs header and "WATCHING" already use.

**Route B**, additionally:
```dart
abstract final class RaSize { static const xs = 11.0, sm = 12.0, md = 13.0, base = 15.0, lg = 18.0, xl = 20.0; }
```
Mapping: 10, 11 → `xs`; 12 → `sm`; 13 → `md`; 14, 15 → `base`; 16, 17, 18 → `lg`; 19, 20 → `xl`.
22 and above stay as they are (display sizes, already passed through `displayStyle`).

## Steps

**Route A**
1. Add `capsLabel` to `app/lib/theme.dart` directly after `displayStyle`.
2. Run `grep -rn "toUpperCase()" app/lib/screens app/lib/widgets`. For each hit whose `Text` style has a
   `letterSpacing`, replace that `TextStyle(...)` with `capsLabel(color: <its colour>, size: <10 or 11>)`. Keep the
   colour exactly as it was, and keep `maxLines`/`overflow`/`textAlign` on the `Text`.
3. Skip `chat_widgets.dart:58` (an avatar initial, not a label) and `share_card.dart:44` (the share card follows
   the posts' own type, so leave it).
4. `flutter analyze`, `flutter test`.

**Route B**: Route A first, then add `RaSize`, then replace every `fontSize: N` with `fontSize: RaSize.x` using the
mapping, file by file, running `flutter analyze` after each file.

**Route C**: add under "## Structure" in `app/CLAUDE.md`:
`- Text sizes and caps labels are set per widget; there is no shared label style.`

## Scope bounds

- Do not change weights, colours or line heights (except that a label's weight becomes w800 where it was w700, Route A).
- Do not touch `share_card.dart` (it mirrors the posts) or `theme.dart`'s `textTheme`.

## Verification

1. `flutter analyze`, `flutter test` pass.
2. Route A: `grep -rn "letterSpacing" app/lib/screens app/lib/widgets` only shows non-label uses (if any). List them.
3. Screenshot every tab (Matchday, Tournaments, Clubs, Chat, Me), a match screen and a team screen, before and after,
   with `tool/store_screenshots_test.dart` or the running app. Labels should look the same family and weight
   everywhere; check none now overflows its line.
