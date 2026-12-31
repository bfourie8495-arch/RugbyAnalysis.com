"""How good each side is, in points on the scoreboard: the ratings behind the World Cup simulation.

World Rugby's ranking points are where a side stands today, and they move a lot on a narrow defeat: in November 2026
South Africa lost three Tests by 2, 3 and 6 points and fell from 93 to 89. The World Cup is months away, so the
simulation asks a different question: over the last four years, how many points better than each other have the sides
been, allowing for who they played and where?

- Every Test between ranked sides in the last YEARS years counts. A Test a year ago counts half as much as one today.
- A win by more than CAP points counts as CAP: how far a side ran up the score says little about the next close Test.
- RIDGE pulls a side with very few Tests slightly towards the average. Keep it light: at 1.5 it rated Georgia level
  with Australia, because Georgia mostly play weaker sides.
- A side can be better or worse by the tournament than its record says, in every match at once. FORM is that shift.

Settings were chosen by predicting 1,200 Tests between World Cup sides (2014 to 2026) from what was known beforehand:

    known until         ranking points          these ratings
    the day before      0.160, 76% right        0.144, 79% right
    300 days before     0.164, 76% right        0.152, 78% right     (average squared error of the chance; winners picked)

The gain is about four times its standard error over all 1,200, and 2.5 times over the 524 between the top nine. Windows
of four to six years and half-lives of one to two all did about as well, so the exact settings matter little.
The match picks elsewhere in the app and on the site still use ranking points (insights.chance).
"""
import statistics
import numpy as np
import pandas as pd

YEARS, HALF_LIFE, CAP, RIDGE = 4, 365, 25, .1
SPREAD = 9.6  # turns a gap in rating points into a win chance; fitted the day before each Test
FORM = 3.2  # points a side moves in 300 days: what takes the fitted spread from 9.6 the day before to 10.6 that far ahead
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
    """How far a side's rating may have moved by `start`, in points (nothing once the tournament is under way)."""
    days = (pd.Timestamp(start) - pd.Timestamp(today)).days
    return FORM * min(1, max(0, days) / 300) ** .5


def chance(gap):
    """The win chance of a side rated `gap` points better, home advantage already in the gap."""
    return _N.cdf(gap / SPREAD)
