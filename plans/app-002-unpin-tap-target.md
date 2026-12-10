# app-002: 44px tap target for "Unpin this match"

**Blocking status: none.**

## Problem

- **Canon KR-3**, "Touch targets on touch screens" (interface, judgement, hard): at least 44×44px. Canon
  `public-2026.11.06-1`, checksum `2ff9cedd…ab78f`, source UNSLOP. Judgement (the detector does not read Dart).
- Code at `origin/main` `b682b86`.

`app/lib/widgets/chat_widgets.dart:134–139`, in `PinnedMatchCard`:
```dart
IconButton(
  tooltip: 'Unpin this match',
  visualDensity: VisualDensity.compact,
  onPressed: onClear,
  icon: const Icon(Icons.close, size: 18, color: RaColors.faint),
),
```
`VisualDensity.compact` shrinks the button to 40×40. Elsewhere the app deliberately keeps 44px or more,
for example `me_screen.dart:200` `minimumSize: const Size(0, 44)` and `chat_screen.dart:55`
`Size.fromHeight(46)`. This one control is the exception.

## Target

```dart
IconButton(
  tooltip: 'Unpin this match',
  constraints: const BoxConstraints(minWidth: 44, minHeight: 44),
  padding: EdgeInsets.zero,
  onPressed: onClear,
  icon: const Icon(Icons.close, size: 18, color: RaColors.faint),
),
```

## Steps

1. In `app/lib/widgets/chat_widgets.dart`, replace the line `visualDensity: VisualDensity.compact,` (line 136)
   with the two lines `constraints: const BoxConstraints(minWidth: 44, minHeight: 44),` and
   `padding: EdgeInsets.zero,`.
2. From `app/`: `flutter analyze`, `flutter test`.

## Scope bounds

- Only this `IconButton`. The pinned card's top row may grow by up to 4px; that is expected.
- Do not change the icon, its size or colour.

## Verification

1. `flutter analyze` and `flutter test` pass.
2. In a widget test or the running app, `tester.getSize(find.byTooltip('Unpin this match'))` is at least
   `Size(44, 44)`.
3. Screenshot a chat room with a pinned match, before and after: the "WATCHING" row is at most 4px taller and
   nothing else moved.
