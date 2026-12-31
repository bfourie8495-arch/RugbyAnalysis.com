import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:rugby_analysis/main.dart';
import 'package:rugby_analysis/models/clubs.dart';
import 'package:rugby_analysis/models/feeds.dart';
import 'package:rugby_analysis/models/rugby.dart';
import 'package:rugby_analysis/models/sevens.dart';
import 'package:rugby_analysis/models/site_links.dart';
import 'package:rugby_analysis/screens/matchday_screen.dart';
import 'package:rugby_analysis/screens/tournaments_screen.dart';
import 'package:rugby_analysis/services/feed_service.dart';
import 'package:rugby_analysis/state/app_controller.dart';
import 'package:rugby_analysis/widgets/rugby_header.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// International / Club / Sevens, shared by Matchday and Tournaments, and the sevens feed behind it.

Map<String, dynamic> _json(String name) => jsonDecode(File('test/data/$name.json').readAsStringSync()) as Map<String, dynamic>;

class _Feeds implements FeedSource {
  _Feeds({this.missing});

  final String? missing; // a feed that won't load

  @override
  Future<Map<String, dynamic>> load(String name) async {
    if (name == missing) throw const SocketException('offline');
    return _json(name);
  }
}

Finder _in(Type screen, String text) => find.descendant(of: find.byType(screen), matching: find.text(text));
Finder _tab(String label) => find.descendant(of: find.byType(NavigationBar), matching: find.text(label));
Finder _list(Type screen) => find.descendant(of: find.byType(screen), matching: find.byType(Scrollable)).first;

Future<AppController> _open(WidgetTester tester, {double width = 390, String? missing, Map<String, Object> saved = const {}}) async {
  tester.view.physicalSize = Size(width * 3, 2532);
  tester.view.devicePixelRatio = 3;
  addTearDown(tester.view.reset);
  SharedPreferences.setMockInitialValues(saved);
  final c = AppController(source: _Feeds(missing: missing));
  await tester.pumpWidget(RugbyApp(controller: c));
  await c.start();
  await tester.pumpAndSettle();
  return c;
}

void main() {
  testWidgets('the switch changes Matchday and Tournaments together', (tester) async {
    final c = await _open(tester);
    expect(_tab('Clubs'), findsNothing); // clubs are behind the switch now, as on the website

    await tester.tap(_in(MatchdayScreen, 'Club'));
    await tester.pumpAndSettle();
    expect(c.rugby, Rugby.club);
    expect(_in(MatchdayScreen, 'See the tables'), findsNothing); // further down than one screen
    await tester.scrollUntilVisible(_in(MatchdayScreen, 'See the tables'), 600, scrollable: _list(MatchdayScreen), maxScrolls: 100);
    await tester.tap(_in(MatchdayScreen, 'See the tables'));
    await tester.pumpAndSettle();
    expect(c.tab, AppTab.tournaments);
    expect(_in(TournamentsScreen, 'United Rugby Championship'), findsOneWidget);

    await tester.tap(_in(TournamentsScreen, 'Sevens'));
    await tester.pumpAndSettle();
    expect(_in(TournamentsScreen, 'Series standings'), findsOneWidget);
    await tester.tap(_tab('Matchday'));
    await tester.pumpAndSettle();
    await tester.tap(_in(MatchdayScreen, 'Results'));
    await tester.pumpAndSettle();
    expect(_in(MatchdayScreen, 'Latest finals'), findsOneWidget);
  });

  testWidgets('women’s club rugby shows only the women’s competition', (tester) async {
    final c = await _open(tester);
    c.setRugby(Rugby.club);
    c.setGender(Gender.women);
    c.setTab(AppTab.tournaments);
    await tester.pumpAndSettle();
    expect(find.widgetWithText(ChoiceChip, 'URC'), findsNothing);
    final women = c.clubs!.leagues.where((l) => l.gender == Gender.women);
    expect(find.byType(ChoiceChip), findsNWidgets(women.length));
  });

  testWidgets('the choice is kept for next time', (tester) async {
    final c = await _open(tester);
    await tester.tap(_in(MatchdayScreen, 'Sevens'));
    await tester.pumpAndSettle();
    expect((await SharedPreferences.getInstance()).getString('rugby'), 'sevens');
    expect(c.rugby, Rugby.sevens);
  });

  testWidgets('a saved choice opens straight away', (tester) async {
    final c = await _open(tester, saved: {'rugby': 'club'});
    expect(c.rugby, Rugby.club);
    expect(Rugby.fromName('cricket'), Rugby.international);
  });

  testWidgets('sevens failing to load leaves the Tests alone, and says so', (tester) async {
    final c = await _open(tester, missing: 'sevens');
    expect(c.ready, isTrue);
    expect(c.error, isNull);
    await tester.tap(_in(MatchdayScreen, 'Sevens'));
    await tester.pumpAndSettle(); // would time out on an endless spinner
    expect(_in(MatchdayScreen, 'No sevens yet'), findsOneWidget);
    expect(_in(MatchdayScreen, 'Try again'), findsOneWidget);
  });

  testWidgets('the header fits a small phone', (tester) async {
    // The header alone, on a 320-wide screen with the page's margins: an overflow fails the test by itself.
    final c = await _open(tester, width: 320, saved: {'rugby': 'sevens'});
    await tester.pumpWidget(AppScope(
      controller: c,
      child: const MaterialApp(home: Scaffold(body: Padding(padding: EdgeInsets.symmetric(horizontal: 16), child: RugbyHeader()))),
    ));
    await tester.pumpAndSettle();
    for (final label in ['Men', 'Women', 'International', 'Club', 'Sevens']) {
      expect(find.text(label), findsOneWidget);
    }
  });

  group('the sevens feed', () {
    final feed = SevensFeed.fromJson(_json('sevens'));

    test('counts titles once each', () {
      SevensHonour of(SevensSide s, String t) => s.honours.firstWhere((h) => h.team == t);
      expect(of(feed.men, 'New Zealand').wins, 70);
      expect(of(feed.men, 'South Africa').wins, 48);
      expect(of(feed.men, 'Fiji').wins, 48);
    });

    test('leading a series isn’t winning it', () {
      expect(feed.men.playing, isTrue);
      expect(feed.men.table.first, 'Argentina');
      expect(feed.men.champions.first.season, isNot(feed.men.season));
      expect(feed.men.honours.firstWhere((h) => h.team == 'Argentina').series, feed.men.champions.where((s) => s.top.first == 'Argentina').length);
      expect(sevensIdea(feed.men), 'Argentina lead the 2026–27 series on 38 points after two tournaments.');
    });

    test('every nation has a flag', () {
      for (final n in feed.nations.values) {
        expect(n.flag, isNotEmpty, reason: n.name);
      }
    });

    test('the next tournament is the one being played, until its last day', () {
      expect(feed.upcoming(DateTime(2026, 12, 31)).first.name, 'Singapore');
      expect(feed.upcoming(DateTime(2027, 1, 31, 20)).first.name, 'Singapore');
      expect(feed.upcoming(DateTime(2027, 2, 1)).first.name, 'Perth');
      expect(feed.upcoming(DateTime(2028)), isEmpty);
      expect(feed.upcoming(DateTime(2026, 12, 31)).first.dates, '30–31 Jan');
    });

    test('a final is named after its place', () {
      expect(feed.men.results.first.place, 'South Africa');
      expect(feed.men.results.first.when, 'Dec 2026');
    });

    test('links to the right side of the sevens page', () {
      expect(siteSevensUrl(Gender.men), 'https://rugbyanalysis.com/sevens?ref=app#men');
      expect(siteSevensUrl(Gender.women), 'https://rugbyanalysis.com/sevens?ref=app#women');
    });
  });

  test('club Matchday covers a week, whichever competitions play in it', () {
    final feed = ClubsFeed.fromJson(_json('clubs'));
    for (final (week, dates) in [
      (nextClubGames(feed.leagues), [for (final l in feed.leagues) for (final g in l.fixtures) g.date]..sort()),
      (latestClubGames(feed.leagues), [for (final l in feed.leagues) for (final g in l.results) g.date]..sort()),
    ]) {
      final shown = [for (final (_, games) in week) for (final g in games) g.date]..sort();
      expect(shown, isNotEmpty);
      expect(DateTime.parse(shown.last).difference(DateTime.parse(shown.first)).inDays, lessThan(7));
      expect(shown.first == dates.first || shown.last == dates.last, isTrue);
    }
    expect(nextClubGames(const []), isEmpty);
  });
}
