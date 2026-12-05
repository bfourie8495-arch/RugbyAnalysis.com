import 'package:flutter_test/flutter_test.dart';
import 'package:rugby_analysis/models/feeds.dart';
import 'package:rugby_analysis/models/rounds.dart';

Result res(String d, [String h = 'A', String a = 'B']) => Result(date: d, home: h, away: a, homeScore: 20, awayScore: 10);
Fixture fx(String d) => Fixture(date: d, home: 'A', away: 'B');

void main() {
  group('justPlayed (top of Matchday)', () {
    // Matchday's results are newest first.
    final results = [res('2026-11-29'), res('2026-11-28'), res('2026-11-22'), res('2026-11-15')];

    test('on the Monday after a weekend, that weekend’s scores', () {
      final r = justPlayed(results, DateTime(2026, 11, 30, 8));
      expect(r.map((x) => x.date), ['2026-11-29', '2026-11-28']);
    });

    test('four days back still counts, five doesn’t', () {
      expect(justPlayed(results, DateTime(2026, 12, 2)).length, 2); // Sat 28th is 4 days back
      expect(justPlayed(results, DateTime(2026, 12, 3)).map((x) => x.date), ['2026-11-29']);
    });

    test('nothing recent, nothing at the top', () {
      expect(justPlayed(results, DateTime(2026, 12, 20)), isEmpty);
    });

    test('a game dated after today (a feed ahead of the phone’s clock) isn’t shown', () {
      expect(justPlayed([res('2026-12-01')], DateTime(2026, 11, 30)), isEmpty);
    });
  });

  group('latestRound and nextRound (top of a tournament)', () {
    test('the latest round is the newest result and the week before it, newest first', () {
      final oldestFirst = [res('2026-11-08'), res('2026-11-14'), res('2026-11-15'), res('2026-11-21'), res('2026-11-22')];
      expect(latestRound(oldestFirst).map((x) => x.date), ['2026-11-22', '2026-11-21']);
    });

    test('a round spread over a long weekend stays together', () {
      final oldestFirst = [res('2026-11-01'), res('2026-11-13'), res('2026-11-14'), res('2026-11-16')];
      expect(latestRound(oldestFirst).map((x) => x.date), ['2026-11-16', '2026-11-14', '2026-11-13']);
    });

    test('the next round is the first fixture and the week after it', () {
      final f = [fx('2026-12-05'), fx('2026-12-06'), fx('2026-12-11'), fx('2026-12-12'), fx('2026-12-19')];
      expect(nextRound(f).map((x) => x.date), ['2026-12-05', '2026-12-06', '2026-12-11']);
    });

    test('empty in, empty out', () {
      expect(latestRound([]), isEmpty);
      expect(nextRound([]), isEmpty);
    });
  });

  group('Results / Fixtures switch', () {
    test('opens on Results just after games', () {
      expect(defaultView(justPlayed: true, hasFixtures: true), GamesView.results);
    });
    test('opens on Fixtures midweek', () {
      expect(defaultView(justPlayed: false, hasFixtures: true), GamesView.fixtures);
    });
    test('opens on Results when nothing is left to play', () {
      expect(defaultView(justPlayed: false, hasFixtures: false), GamesView.results);
    });
  });

  group('referee flag', () {
    test('the union’s flag goes before the name', () {
      expect(refereeWithFlag("Ben O'Keeffe", 'nz'), "🇳🇿 Ben O'Keeffe");
      expect(refereeWithFlag('Hollie Davidson', 'gb-sct'), '${flagEmoji('gb-sct')} Hollie Davidson');
    });

    test('no flag when the union isn’t known', () {
      expect(refereeWithFlag('Someone New', ''), 'Someone New');
    });

    test('read from the feed', () {
      final d = MatchDetail.fromJson({'ref': 'Andrea Piardi', 'refi': 'it'})!;
      expect(d.refereeLabel, '🇮🇹 Andrea Piardi');
      expect(MatchDetail.fromJson({'ref': 'Someone New'})!.refereeLabel, 'Someone New');
    });
  });
}
