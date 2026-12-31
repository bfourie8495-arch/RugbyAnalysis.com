import 'package:flutter/material.dart';

import '../models/format.dart';
import '../models/rounds.dart';
import '../models/sevens.dart';
import '../models/site_links.dart';
import '../state/app_controller.dart';
import '../theme.dart';
import '../widgets/common.dart';
import '../widgets/match_tiles.dart' show TileList;
import '../widgets/rugby_header.dart';

/// The page both sevens screens share: the header, then the loading or offline state, or [children].
class _SevensPage extends StatelessWidget {
  const _SevensPage({required this.children});

  final List<Widget> Function(AppController c, SevensFeed feed) children;

  @override
  Widget build(BuildContext context) {
    final c = AppScope.of(context);
    final feed = c.sevens;
    return RefreshIndicator(
      onRefresh: c.refresh,
      color: RaColors.gold,
      child: ListView(
        padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
        children: [
          const RugbyHeader(),
          if (feed == null)
            Padding(
              padding: const EdgeInsets.only(top: 60),
              child: FeedStatus(
                title: 'No sevens yet',
                error: c.sevensFailed ? 'Couldn’t load the sevens. Check your connection and try again.' : null,
                onRetry: c.refresh,
              ),
            )
          else ...[
            ...children(c, feed),
            const SizedBox(height: 16),
            WebsiteButton(label: 'Full sevens page on the website', url: siteSevensUrl(c.gender)),
            const FooterLinks(),
          ],
        ],
      ),
    );
  }
}

/// Matchday with Sevens chosen: the next tournaments, or the latest finals.
class SevensMatchday extends StatelessWidget {
  const SevensMatchday({super.key});

  @override
  Widget build(BuildContext context) => _SevensPage(children: (c, feed) {
        final side = feed.side(c.gender);
        final next = feed.upcoming(DateTime.now());
        final screen = 'sevens-matchday-${c.gender.name}';
        final view = c.viewFor(screen, defaultView(justPlayed: false, hasFixtures: next.isNotEmpty));
        return [
          const SizedBox(height: 8),
          GamesSwitch(value: view, onChanged: (v) => c.setView(screen, v)),
          if (view == GamesView.results) ...[
            const SectionTitle('Latest finals'),
            if (side.results.isEmpty)
              const EmptyNote('No finals yet', 'They show here once a tournament is over.')
            else
              TileList(children: [for (final r in side.results) _FinalTile(feed: feed, result: r)]),
          ] else if (next.isEmpty) ...[
            const SizedBox(height: 16),
            const EmptyNote('No tournaments to come', 'Next season’s calendar isn’t out yet.'),
          ] else ...[
            const SectionTitle('Next tournament'),
            _NextEvent(next.first),
            if (next.length > 1) ...[
              const SectionTitle('Later this season'),
              TileList(children: [for (final e in next.skip(1)) _EventRow(e)]),
            ],
          ],
        ];
      });
}

/// Tournaments with Sevens chosen: this season's standings, what each nation has won, the series champions.
class SevensTournaments extends StatelessWidget {
  const SevensTournaments({super.key});

  @override
  Widget build(BuildContext context) => _SevensPage(children: (c, feed) {
        final s = feed.side(c.gender);
        return [
          const SizedBox(height: 14),
          if (sevensIdea(s) case final idea?)
            RaCard(padding: const EdgeInsets.all(16), child: Text(idea, style: const TextStyle(fontWeight: FontWeight.w700, height: 1.35))),
          SectionTitle(s.playing ? 'Series standings' : 'Final standings', note: '${s.season} · top ${s.table.length}'),
          TileList(children: [
            for (final (i, t) in s.table.indexed) _NationRow(feed: feed, team: t, position: i + 1, first: i == 0),
          ]),
          SectionTitle('Who has won the most', note: 'Since ${s.since}'),
          _HonoursTable(feed: feed, side: s),
          const SectionTitle('Series champions'),
          TileList(children: [
            for (final x in s.champions.take(8))
              if (x.top.isNotEmpty) _NationRow(feed: feed, team: x.top.first, note: x.season, trailing: x.points == null ? '' : '${x.points} pts'),
          ]),
        ];
      });
}

class _NextEvent extends StatelessWidget {
  const _NextEvent(this.event);

  final SevensEvent event;

  @override
  Widget build(BuildContext context) {
    final days = daysUntil(event.start);
    return RaCard(
      padding: const EdgeInsets.all(16),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(event.name, style: displayStyle(20)),
        const SizedBox(height: 4),
        Text('${event.dates} · ${event.venue}', style: const TextStyle(color: RaColors.muted)),
        const SizedBox(height: 10),
        Text(days > 1 ? 'In $days days' : days == 1 ? 'Starts tomorrow' : 'On now', style: displayStyle(15, color: RaColors.gold)),
      ]),
    );
  }
}

class _EventRow extends StatelessWidget {
  const _EventRow(this.event);

  final SevensEvent event;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
        child: Row(children: [
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(event.name, style: const TextStyle(fontWeight: FontWeight.w700)),
              const SizedBox(height: 2),
              Text(event.venue, style: const TextStyle(fontSize: 12, color: RaColors.faint)),
            ]),
          ),
          const SizedBox(width: 12),
          Text(event.dates, style: const TextStyle(fontWeight: FontWeight.w700, color: RaColors.muted)),
        ]),
      );
}

/// A Cup final: where and when, then the two sides with the winner in bold.
class _FinalTile extends StatelessWidget {
  const _FinalTile({required this.feed, required this.result});

  final SevensFeed feed;
  final SevensFinal result;

  @override
  Widget build(BuildContext context) {
    final r = result;
    Widget row(String team, int? score, bool won) => Padding(
          padding: const EdgeInsets.only(top: 6),
          child: Row(children: [
            TeamBadge(feed.nation(team), size: 24),
            const SizedBox(width: 10),
            Expanded(
              child: Text(team,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(fontWeight: won ? FontWeight.w800 : FontWeight.w600, color: won ? RaColors.ink : RaColors.muted)),
            ),
            if (score != null) Text('$score', style: displayStyle(17, color: won ? RaColors.ink : RaColors.faint)),
          ]),
        );
    return Padding(
      padding: const EdgeInsets.fromLTRB(14, 10, 14, 12),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Row(children: [
          Expanded(child: Text(r.place, style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w700, color: RaColors.muted))),
          Text(r.when, style: const TextStyle(fontSize: 12, color: RaColors.faint)),
        ]),
        row(r.champion, r.championScore, true),
        if (r.runnerUp.isNotEmpty) row(r.runnerUp, r.runnerUpScore, false),
      ]),
    );
  }
}

class _NationRow extends StatelessWidget {
  const _NationRow({required this.feed, required this.team, this.position, this.first = false, this.note, this.trailing = ''});

  final SevensFeed feed;
  final String team;
  final int? position;
  final bool first; // the leader: the one gold number on the card
  final String? note;
  final String trailing;

  @override
  Widget build(BuildContext context) => Container(
        constraints: const BoxConstraints(minHeight: tapSize),
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 6),
        child: Row(children: [
          if (position != null)
            SizedBox(
                width: 24, child: Text('$position', style: TextStyle(fontWeight: FontWeight.w800, color: first ? RaColors.gold : RaColors.muted))),
          if (note != null) SizedBox(width: 78, child: Text(note!, style: const TextStyle(fontSize: 13, color: RaColors.muted))),
          TeamBadge(feed.nation(team), size: 24),
          const SizedBox(width: 10),
          Expanded(child: Text(team, overflow: TextOverflow.ellipsis, style: const TextStyle(fontWeight: FontWeight.w700))),
          if (trailing.isNotEmpty) Text(trailing, style: const TextStyle(fontSize: 13, color: RaColors.faint)),
        ]),
      );
}

/// Series titles, tournament wins, Olympic golds and World Cups for each nation that has won something.
class _HonoursTable extends StatelessWidget {
  const _HonoursTable({required this.feed, required this.side});

  final SevensFeed feed;
  final SevensSide side;

  static const _cols = [('Series', 48.0), ('Events', 50.0), ('Golds', 42.0), ('RWC', 38.0)];

  @override
  Widget build(BuildContext context) {
    const head = TextStyle(fontSize: 11, fontWeight: FontWeight.w700, color: RaColors.faint);
    Widget cell(String s, double w, TextStyle style) => SizedBox(width: w, child: Text(s, textAlign: TextAlign.right, style: style));
    return Container(
      decoration: cardDecoration(),
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        Row(children: [const Expanded(child: Text('Nation', style: head)), for (final (h, w) in _cols) cell(h, w, head)]),
        const SizedBox(height: 4),
        for (final h in side.honours)
          Container(
            constraints: const BoxConstraints(minHeight: 40),
            decoration: const BoxDecoration(border: Border(top: BorderSide(color: RaColors.line))),
            child: Row(children: [
              TeamBadge(feed.nation(h.team), size: 22),
              const SizedBox(width: 8),
              Expanded(child: Text(h.team, overflow: TextOverflow.ellipsis, style: const TextStyle(fontWeight: FontWeight.w600))),
              for (final (i, v) in [h.series, h.wins, h.olympics, h.worldCups].indexed)
                cell(v == 0 ? '–' : '$v', _cols[i].$2,
                    TextStyle(fontSize: 13, fontWeight: i == 1 ? FontWeight.w800 : FontWeight.w500, color: v == 0 ? RaColors.faint : RaColors.ink)),
            ]),
          ),
        const SizedBox(height: 8),
        const Text('Finished series, tournaments won, Olympic golds and World Cup Sevens titles.',
            style: TextStyle(fontSize: 12, color: RaColors.faint)),
      ]),
    );
  }
}
