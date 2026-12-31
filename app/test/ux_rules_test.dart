import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:rugby_analysis/main.dart';
import 'package:rugby_analysis/models/feeds.dart';
import 'package:rugby_analysis/screens/match_screen.dart';
import 'package:rugby_analysis/screens/me_screen.dart';
import 'package:rugby_analysis/screens/tournaments_screen.dart';
import 'package:rugby_analysis/services/feed_service.dart';
import 'package:rugby_analysis/state/app_controller.dart';
import 'package:rugby_analysis/theme.dart';
import 'package:rugby_analysis/widgets/club_tiles.dart';
import 'package:rugby_analysis/widgets/common.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// The UX rules in CLAUDE.md, each as something that can fail.

class _Feeds implements FeedSource {
  bool offline = false;

  @override
  Future<Map<String, dynamic>> load(String name) async {
    if (offline) throw const SocketException('offline');
    return jsonDecode(File('test/data/$name.json').readAsStringSync()) as Map<String, dynamic>;
  }
}

Future<AppController> _started({Future<bool> Function()? enableAlerts}) async {
  SharedPreferences.setMockInitialValues({});
  final c = AppController(source: _Feeds(), enableAlerts: enableAlerts);
  await c.start();
  return c;
}

Widget _app(AppController c, Widget home) => AppScope(controller: c, child: MaterialApp(theme: buildTheme(), home: home));

void _phone(WidgetTester tester) {
  tester.view.physicalSize = const Size(1170, 2532);
  tester.view.devicePixelRatio = 3;
  addTearDown(tester.view.reset);
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('never confirm what didn’t happen', () {
    test('a reminder isn’t set when the phone blocks alerts', () async {
      final c = await _started(enableAlerts: () async => false);
      final f = c.matchday!.men.fixtures.first;
      expect(await c.toggleReminder(Gender.men, f), isNull);
      expect(c.hasReminder(Gender.men, f), isFalse);
      expect(c.alerts.reminders, isEmpty);
    });

    test('a reminder is set and removed when alerts are allowed', () async {
      final c = await _started(enableAlerts: () async => true);
      final f = c.matchday!.men.fixtures.first;
      expect(await c.toggleReminder(Gender.men, f), isTrue);
      expect(c.hasReminder(Gender.men, f), isTrue);
      expect(await c.toggleReminder(Gender.men, f), isFalse);
      expect(c.hasReminder(Gender.men, f), isFalse);
    });

    testWidgets('the match screen says alerts are blocked', (tester) async {
      _phone(tester);
      final c = await _started(enableAlerts: () async => false);
      await tester.pumpWidget(_app(c, MatchScreen(gender: Gender.men, fixture: c.matchday!.men.fixtures.first)));
      await tester.pumpAndSettle();
      await tester.ensureVisible(find.text('Remind me before kick-off'));
      await tester.tap(find.text('Remind me before kick-off'));
      await tester.pumpAndSettle();
      expect(find.text('No reminder set: alerts are blocked in your phone’s settings.'), findsOneWidget);
      expect(find.text('Reminder set · tap to remove'), findsNothing);
    });
  });

  test('two taps on "turn on alerts" ask the phone once', () async {
    var asked = 0;
    final answer = Completer<bool>();
    final c = await _started(enableAlerts: () {
      asked++;
      return answer.future;
    });
    final first = c.turnOnAlerts(), second = c.turnOnAlerts();
    expect(c.turningOnAlerts, isTrue);
    answer.complete(true);
    expect(await first, isTrue);
    expect(await second, isTrue);
    expect(asked, 1);
    expect(c.turningOnAlerts, isFalse);
  });

  group('removing can be undone', () {
    test('undo puts your team back first, not last', () async {
      final c = await _started();
      c.toggleFollow(Gender.men, 'South Africa');
      c.toggleFollow(Gender.men, 'Ireland');
      final undo = c.unfollow(Gender.men, 'South Africa');
      expect(c.isMyTeam(Gender.men, 'Ireland'), isTrue);
      undo();
      expect(c.follows.toList(), ['m|South Africa', 'm|Ireland']);
      undo(); // a second time changes nothing
      expect(c.follows.toList(), ['m|South Africa', 'm|Ireland']);
    });

    testWidgets('the cross on Me offers Undo', (tester) async {
      _phone(tester);
      final c = await _started();
      c.toggleFollow(Gender.men, 'South Africa');
      await tester.pumpWidget(_app(c, const MeScreen(standalone: true)));
      await tester.pumpAndSettle();
      await tester.tap(find.byTooltip('Unfollow South Africa'));
      await tester.pumpAndSettle();
      expect(c.follows, isEmpty);
      await tester.tap(find.text('Undo'));
      await tester.pumpAndSettle();
      expect(c.follows, contains('m|South Africa'));
    });
  });

  testWidgets('offline, Tournaments says why and tries again', (tester) async {
    _phone(tester);
    SharedPreferences.setMockInitialValues({});
    final feeds = _Feeds()..offline = true;
    final c = AppController(source: feeds);
    await tester.pumpWidget(RugbyApp(controller: c));
    await c.start();
    c.setTab(AppTab.tournaments);
    await tester.pumpAndSettle(); // would time out on an endless spinner
    final retry = find.descendant(of: find.byType(TournamentsScreen), matching: find.text('Try again'));
    expect(retry, findsOneWidget);
    feeds.offline = false;
    await tester.tap(retry);
    await tester.pumpAndSettle();
    expect(find.descendant(of: find.byType(TournamentsScreen), matching: find.text('Where things stand')), findsOneWidget);
  });

  testWidgets('team search ignores stray spaces, and says when nothing matches', (tester) async {
    _phone(tester);
    final c = await _started();
    await tester.pumpWidget(_app(c, const MeScreen(standalone: true)));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Add teams'));
    await tester.pumpAndSettle();
    await tester.enterText(find.byType(TextField), ' ireland ');
    await tester.pumpAndSettle();
    expect(find.widgetWithText(CheckboxListTile, 'Ireland'), findsOneWidget);
    await tester.enterText(find.byType(TextField), 'zzz');
    await tester.pumpAndSettle();
    expect(find.text('No team called “zzz”'), findsOneWidget);
  });

  testWidgets('tap targets are at least 48 high', (tester) async {
    _phone(tester);
    final c = await _started();
    await tester.pumpWidget(_app(
      c,
      Scaffold(
        body: Column(children: [
          GenderSwitch(value: Gender.men, onChanged: (_) {}),
          ClubGameTile(game: c.clubs!.leagues.expand((l) => l.results).first),
        ]),
      ),
    ));
    await tester.pumpAndSettle();
    expect(tester.getSize(find.byType(GenderSwitch)).height, greaterThanOrEqualTo(tapSize));
    final clubs = find.descendant(of: find.byType(ClubGameTile), matching: find.byType(InkWell));
    expect(clubs, findsNWidgets(2));
    for (final e in clubs.evaluate()) {
      expect(e.size!.height, greaterThanOrEqualTo(tapSize));
    }
  });
}
