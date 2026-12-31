import 'package:flutter/material.dart';

import '../models/clubs.dart';
import '../models/feeds.dart';
import '../models/rounds.dart';
import '../state/app_controller.dart';
import '../theme.dart';
import '../widgets/club_tiles.dart';
import '../widgets/common.dart';
import '../widgets/match_tiles.dart' show TileList;
import '../widgets/rugby_header.dart';

/// Matchday with Club chosen: the latest or the next week of club rugby, one competition at a time,
/// those with a club you follow first. Tables and the rest of each season are on the Tournaments tab.
class ClubMatchday extends StatelessWidget {
  const ClubMatchday({super.key});

  @override
  Widget build(BuildContext context) {
    final c = AppScope.of(context);
    final feed = c.clubs;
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
                title: 'No club rugby yet',
                error: c.clubsFailed ? 'Couldn’t load the clubs. Check your connection and try again.' : null,
                onRetry: c.refresh,
              ),
            )
          else
            ..._content(c, feed),
        ],
      ),
    );
  }

  List<Widget> _content(AppController c, ClubsFeed feed) {
    bool mine(ClubLeague l) => l.table.any((r) => c.isFollowingClub(r.club));
    final all = [for (final l in feed.leagues) if (l.gender == c.gender) l];
    final leagues = [...all.where(mine), ...all.where((l) => !mine(l))];
    final played = latestClubGames(leagues), next = nextClubGames(leagues);
    final last = played.isEmpty ? null : DateTime.tryParse(played.map((x) => x.$2.first.date).reduce((a, b) => a.compareTo(b) > 0 ? a : b));
    final recent = last != null && DateTime.now().difference(last).inDays <= 4;
    final screen = 'club-matchday-${c.gender.name}';
    final view = c.viewFor(screen, defaultView(justPlayed: recent, hasFixtures: next.isNotEmpty));
    final shown = view == GamesView.results ? played : next;
    return [
      const SizedBox(height: 8),
      GamesSwitch(value: view, onChanged: (v) => c.setView(screen, v)),
      if (shown.isEmpty) ...[
        const SizedBox(height: 16),
        EmptyNote(
          view == GamesView.results ? 'No results yet' : 'No club games to come',
          view == GamesView.results ? 'Scores show here once the games are played.' : 'The next fixtures aren’t out yet.',
        ),
      ],
      for (final (league, games) in shown) ...[
        SectionTitle(league.name, note: '${games.length} game${games.length == 1 ? '' : 's'}'),
        TileList(children: [for (final g in games) ClubGameTile(game: g, showComp: false)]),
      ],
      const SizedBox(height: 16),
      OutlinedButton.icon(
        style: OutlinedButton.styleFrom(minimumSize: const Size.fromHeight(tapSize), side: const BorderSide(color: RaColors.line2)),
        onPressed: () => c.setTab(AppTab.tournaments),
        icon: const Icon(Icons.table_chart_outlined, size: 18),
        label: Text(c.gender == Gender.women ? 'See the table' : 'See the tables', style: const TextStyle(fontWeight: FontWeight.w700)),
      ),
      const FooterLinks(),
    ];
  }
}
