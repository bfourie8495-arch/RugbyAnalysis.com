"""How good each side is, in points on the scoreboard: the ratings behind the World Cup simulation.

World Rugby's ranking points are where a side stands today, and they move a lot on a narrow defeat: in November 2026
South Africa lost three Tests by 2, 3 and 6 points and fell from 93 to 89. The World Cup is months away, so the
simulation asks a different question: over the last four years, how many points better than each other have the sides
been, allowing for who they played and where?

- Every Test between ranked sides in the last YEARS years counts. A Test a year ago counts half as much as one today.
- A win by more than CAP points counts as CAP: how far a side ran up the score says little about the next close Test.
- RIDGE pulls a side with very few Tests slightly towards the average. Keep it light: at 1.5 it rated Georgia level
  with Australia, because Georgia mostly play weaker sides.
- A side can be better or worse than its record for a whole tournament at once. Over 5,292 pairs of Tests by the same
  side within 50 days since 1987, results leaned the same way by about 4 points a match (90% range 3.2 to 4.4). FORM is
  that shift. With SPREAD it gives the total scatter fitted to past Tests: 9.6 the day before, 10.6 a year or so out.

Settings were chosen by predicting 1,200 Tests between World Cup sides (2014 to 2026) from what was known beforehand:

    known until         ranking points          these ratings
    the day before      0.160, 76% right        0.144, 79% right
    300 days before     0.164, 76% right        0.152, 78% right     (average squared error of the chance; winners picked)

The gain is about four times its standard error over all 1,200, and 2.5 times over the 524 between the top nine. Windows
of four to six years and half-lives of one to two all did about as well, so the exact settings matter little.

Further back, with nothing refitted, both known 300 days before (average squared error, ranking points v these ratings):
1987 to 2013, 0.180 v 0.167, winners picked 72.9% v 75.7%. Before 1987 ranking points do better (0.216 v 0.227): sides
played a handful of Tests a year, too few for four years of scores to say much. Replaying the ten World Cups from the
eve of each, the winner was given a 33% chance on average, against 28% from ranking points.
The match picks elsewhere in the app and on the site still use ranking points (insights.chance).
"""
import statistics
import numpy as np
import pandas as pd

YEARS, HALF_LIFE, CAP, RIDGE = 4, 365, 25, .1
SPREAD = 8.5  # the scatter of one match, in rating points
FORM_NOW, FORM_FAR = 3.2, 4.5  # how far a side runs above or below its rating in every match: at kick-off, and 300 days out
_N = statistics.NormalDist()


def margin_ratings(res, end, teams):
    """({side: points better than the average of `teams`}, home advantage in points), from Tests before or on `end`."""
    ix = {t: i for i, t in enumerate(sorted(teams))}
    day, end = pd.to_datetime(res.date), pd.Timestamp(end)
    g = res[(day <= end) & (day > end - pd.Timedelta(days=365 * YEARS)) & res.home_team.isin(ix) & res.away_team.isin(ix)]
    X, r = np.zeros((len(g), len(ix) + 1)), np.arange(len(g))
    X[r, g.home_team.map(ix)] = 1
    X[r, g.away_team.map(ix)] = -1
    X[r, -1] = ~g.neutral.astype(str).str.strip().str.upper().eq('TRUE')
    w = .5 ** ((end - pd.to_datetime(g.date)).dt.days.values / HALF_LIFE)
    y = np.clip((g.home_score - g.away_score).astype(float).values, -CAP, CAP)
    b = np.linalg.solve(X.T @ (X * w[:, None]) + np.diag([RIDGE] * len(ix) + [0]), X.T @ (w * y))
    return {t: float(b[i]) for t, i in ix.items()}, float(b[-1])


def drift(today, start):
    """How far a side may run above or below its rating for the whole of a tournament that starts on `start`."""
    days = (pd.Timestamp(start) - pd.Timestamp(today)).days
    return FORM_NOW + (FORM_FAR - FORM_NOW) * min(1, max(0, days) / 300)


def chance(gap):
    """The win chance of a side rated `gap` points better, home advantage already in the gap."""
    return _N.cdf(gap / SPREAD)
