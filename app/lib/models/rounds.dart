// What just happened and what's next, for the top of Matchday and of each tournament.
//
// Someone opening the app after a weekend wants the scores first, then the next games, without
// scrolling past everything else. These pick out that slice; the screens put it at the top and keep
// the rest further down. Pure functions, so tests can pin the dates.

import 'feeds.dart';

DateTime? _day(String d) => DateTime.tryParse(d.length >= 10 ? d.substring(0, 10) : d);

/// Results played in the last [days] days before [now] (today counts), in the order given.
/// Matchday's results are newest first, so this is too.
List<Result> justPlayed(List<Result> results, DateTime now, {int days = 4}) {
  final today = DateTime(now.year, now.month, now.day);
  final from = today.subtract(Duration(days: days));
  return [
    for (final r in results)
      if (_day(r.date) case final d? when !d.isBefore(from) && !d.isAfter(today)) r
  ];
}

/// A tournament's latest round: the newest result and every result within [span] days before it,
/// newest first. [oldestFirst] is the tournament's results as the feed lists them.
List<Result> latestRound(List<Result> oldestFirst, {int span = 6}) {
  if (oldestFirst.isEmpty) return const [];
  final last = _day(oldestFirst.last.date);
  if (last == null) return [oldestFirst.last];
  final from = last.subtract(Duration(days: span));
  return [
    for (final r in oldestFirst.reversed)
      if (_day(r.date) case final d? when !d.isBefore(from)) r
  ];
}

/// A tournament's next round: the first fixture and every fixture within [span] days after it,
/// soonest first. [fixtures] are soonest first, as the feed lists them.
List<Fixture> nextRound(List<Fixture> fixtures, {int span = 6}) {
  if (fixtures.isEmpty) return const [];
  final first = _day(fixtures.first.date);
  if (first == null) return [fixtures.first];
  final until = first.add(Duration(days: span));
  return [
    for (final f in fixtures)
      if (_day(f.date) case final d? when !d.isAfter(until)) f
  ];
}

/// The Results / Fixtures switch at the top of Matchday and of each tournament.
enum GamesView {
  results('Results'),
  fixtures('Fixtures');

  const GamesView(this.label);
  final String label;
}

/// Which side of the switch a screen opens on: Results just after games (something in the last few
/// days), or when nothing is left to play; otherwise Fixtures.
GamesView defaultView({required bool justPlayed, required bool hasFixtures}) =>
    justPlayed || !hasFixtures ? GamesView.results : GamesView.fixtures;
