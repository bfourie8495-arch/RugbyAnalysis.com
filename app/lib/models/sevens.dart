import 'dart:ui' show Color;

import 'feeds.dart' show Gender, Nation;

// The sevens feed (rugbyanalysis.com/app/sevens.json, built by pipeline/build_app_sevens.py): the season's
// tournaments, the latest finals, the series standings and champions, and each nation's honours.

String _s(Object? x) => x == null ? '' : '$x';
int _n(Object? x) => x is num ? x.toInt() : 0;
int? _i(Object? x) => x is num ? x.toInt() : null;
List<Object?> _l(Object? x) => x is List ? x : const [];
Map<String, dynamic> _m(Object? x) => x is Map ? x.cast<String, dynamic>() : const {};

Color _colour(Object? hex, Color fallback) {
  final h = _s(hex).replaceFirst('#', '');
  final v = int.tryParse(h, radix: 16);
  return v == null || h.length != 6 ? fallback : Color(0xFF000000 | v);
}

const _months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

/// A tournament on the season's calendar. Sevens is played over a weekend, so it has days, not a kick-off.
class SevensEvent {
  SevensEvent.fromJson(Map<String, dynamic> j)
      : name = _s(j['n']),
        start = DateTime.tryParse(_s(j['s'])) ?? DateTime(1970),
        end = DateTime.tryParse(_s(j['e'])) ?? DateTime(1970),
        venue = _s(j['v']);

  final String name; // 'Singapore'
  final DateTime start, end;
  final String venue;

  /// '30–31 Jan', or '30 Jan – 1 Feb' across two months.
  String get dates => start.month == end.month
      ? '${start.day}–${end.day} ${_months[end.month - 1]}'
      : '${start.day} ${_months[start.month - 1]} – ${end.day} ${_months[end.month - 1]}';
}

/// A tournament's Cup final. The runner-up and score are missing for a few.
class SevensFinal {
  SevensFinal.fromJson(Map<String, dynamic> j)
      : title = _s(j['t']),
        month = _s(j['ym']),
        champion = _s(j['ch']),
        runnerUp = _s(j['ru']),
        championScore = _i(j['s1']),
        runnerUpScore = _i(j['s2']);

  final String title; // '2026 South Africa Sevens'
  final String month; // '2026-12'
  final String champion, runnerUp;
  final int? championScore, runnerUpScore;

  /// 'Dec 2026'
  String get when {
    final d = DateTime.tryParse('$month-01');
    return d == null ? month : '${_months[d.month - 1]} ${d.year}';
  }

  /// 'South Africa' for the '2026 South Africa Sevens': the month already says the year.
  String get place => title.replaceFirst(RegExp(r'^\d{4} '), '').replaceFirst(RegExp(r" (Women's )?Sevens"), '');
}

/// A finished series: the top three and the champions' points.
class SevensSeason {
  SevensSeason.fromJson(Map<String, dynamic> j)
      : season = _s(j['s']),
        top = [for (final t in _l(j['top'])) _s(t)],
        points = _i(j['pts']);

  final String season; // '2025–26'
  final List<String> top;
  final int? points;
}

/// What a nation has won. [series] counts finished seasons only: leading one isn't winning it.
class SevensHonour {
  SevensHonour(this.team, this.series, this.wins, this.finals, this.olympics, this.worldCups);

  static SevensHonour? fromJson(Object? x) {
    final r = _l(x);
    return r.length < 6 ? null : SevensHonour(_s(r[0]), _n(r[1]), _n(r[2]), _n(r[3]), _n(r[4]), _n(r[5]));
  }

  final String team;
  final int series, wins, finals, olympics, worldCups;
}

/// The men's or the women's sevens.
class SevensSide {
  SevensSide.fromJson(Map<String, dynamic> j)
      : since = _s(j['since']),
        season = _s(j['season']),
        playing = j['playing'] == true,
        rounds = _n(j['rounds']),
        points = _i(j['points']),
        table = [for (final t in _l(j['table'])) _s(t)],
        results = [for (final r in _l(j['results'])) SevensFinal.fromJson(_m(r))],
        champions = [for (final r in _l(j['champions'])) SevensSeason.fromJson(_m(r))],
        honours = [for (final r in _l(j['honours'])) if (SevensHonour.fromJson(r) case final h?) h];

  final String since; // the first season on record, '1999–2000'
  final String season; // the season [table] is from
  final bool playing; // that season isn't over
  final int rounds; // tournaments played in it
  final int? points; // the leaders' points
  final List<String> table; // the top six, in order
  final List<SevensFinal> results; // newest first
  final List<SevensSeason> champions; // newest first
  final List<SevensHonour> honours; // most series titles first
}

class SevensFeed {
  SevensFeed.fromJson(Map<String, dynamic> j)
      : asOf = _s(j['asOf']),
        calendar = [for (final e in _l(j['calendar'])) SevensEvent.fromJson(_m(e))],
        men = SevensSide.fromJson(_m(j['m'])),
        women = SevensSide.fromJson(_m(j['w'])),
        nations = {
          for (final e in _m(j['nations']).entries)
            e.key: Nation(
              name: e.key,
              code: _s(_m(e.value)['code']),
              iso: _s(_m(e.value)['iso']),
              primary: _colour(_m(e.value)['p'], const Color(0xFF2E4A7A)),
              onPrimary: _colour(_m(e.value)['onp'], const Color(0xFFFFFFFF)),
            ),
        };

  final String asOf;
  final List<SevensEvent> calendar; // soonest first; the men and women play at the same events
  final SevensSide men, women;
  final Map<String, Nation> nations;

  SevensSide side(Gender g) => g == Gender.women ? women : men;
  Nation nation(String t) => nations[t] ?? Nation.unknown(t);

  /// The tournaments not over yet, the one being played (or the next one) first.
  List<SevensEvent> upcoming(DateTime now) {
    final today = DateTime(now.year, now.month, now.day);
    return [for (final e in calendar) if (!e.end.isBefore(today)) e];
  }
}

/// The one sentence to take away: 'Argentina lead the 2026–27 series on 38 points after two tournaments.'
String? sevensIdea(SevensSide s) {
  if (s.table.isEmpty) return null;
  final pts = s.points == null ? '' : ' on ${s.points} points';
  if (!s.playing) return '${s.table.first} won the ${s.season} series$pts.';
  const words = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'];
  final n = s.rounds < words.length ? words[s.rounds] : '${s.rounds}';
  return '${s.table.first} lead the ${s.season} series$pts after $n tournament${s.rounds == 1 ? '' : 's'}.';
}
