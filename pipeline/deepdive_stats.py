"""The numbers behind the deep dives (rugbyanalysis.com/deep-dive): the same measures for each of the top nine in
World Rugby's rankings, from the results file, players.json, stats_tests.json and deepdive_inputs.json.

An edition is frozen at deepdive_inputs.json's `asof` date, so running it again gives the same pages. For a new
edition, refresh that file, run build_deepdives.py and re-read every finding: the words are written by hand.

Two traps in the line-ups: a player we could not identify is stored as -1, and before 2024 about half the teams are
all -1. Anything about who played must use complete() teams only.
"""
import collections, json, os, re
import numpy as np
import pandas as pd
import insights

HERE = os.path.dirname(os.path.abspath(__file__))
N9 = ['France', 'Ireland', 'New Zealand', 'South Africa', 'England', 'Scotland', 'Argentina', 'Australia', 'Wales']
TOP4 = N9[:4]
# Measures below use this window unless they say otherwise.
SINCE = pd.Timestamp('2022-07-01')  # the last four and a half years: one World Cup cycle and the run-in to the next
FINAL = pd.Timestamp('2027-11-13')
YEARS = list(range(2016, 2027))
# How far each side got at every World Cup, 1987 to 2023. By hand: the results file has no Tests between two sides
# outside the top ten before 2003, so it misses some knockout games (Scotland's 1991 quarter-final v Western Samoa).
WC = {'South Africa': '- - W S Q W Q S W W', 'New Zealand': 'W S F S S Q W W S F', 'Ireland': 'Q Q Q P Q P Q Q Q Q',
      'France': 'F Q S F S S F Q Q Q', 'England': 'Q F S Q W F Q P F S', 'Scotland': 'Q S Q Q Q Q P Q P P',
      'Australia': 'S W Q W F Q S F Q P', 'Argentina': 'P P P Q P S Q S P S', 'Wales': 'S P P Q Q P S Q S Q'}
WC = {t: v.split() for t, v in WC.items()}

ACCENT = {'Francois Cros': 'François Cros', 'Andre Esterhuizen': 'André Esterhuizen', 'Handre Pollard': 'Handré Pollard',
          'Matias Moroni': 'Matías Moroni', 'Tomas Lavanini': 'Tomás Lavanini', 'Julian Montoya': 'Julián Montoya'}


def load():
    inp = json.load(open(os.path.join(HERE, 'deepdive_inputs.json'), encoding='utf-8'))
    M = pd.read_csv(os.path.join(HERE, 'RugbyResults_AllNations_Detailed.csv'), sep=';')
    P = json.load(open(os.path.join(HERE, 'players.json'), encoding='utf-8'))
    S = json.load(open(os.path.join(HERE, 'stats_tests.json'), encoding='utf-8'))
    M['date'] = pd.to_datetime(M.date.str.replace('/', '-'))
    M = M.sort_values('date', kind='stable').reset_index(drop=True)  # players.json and stats_tests.json use these positions
    M = M[M.date <= inp['asof']]
    pre = insights.replay(M)  # the model's chance for the home side, before each Test
    lu, st, kick = {int(k): v for k, v in P['lu']['m'].items()}, {int(k): v for k, v in S['m'].items()}, S['k'].index('kicksFromHand')
    rows = []
    for r in M[M.date >= '2011-01-01'].itertuples():
        neutral = insights.is_neutral(r)
        for me, o in ((0, 1), (1, 0)):
            a, b = ('home_', 'away_') if me == 0 else ('away_', 'home_')
            g = lambda c: getattr(r, a + c)
            x = dict(i=r.Index, date=r.date, y=r.date.year, team=g('team'), opp=getattr(r, b + 'team'), pf=int(g('score')),
                     pa=int(getattr(r, b + 'score')), venue='N' if neutral else 'HA'[me], city=r.city, country=r.country,
                     pw=pre[r.Index] if me == 0 else 1 - pre[r.Index])
            for c in ('tries', 'cons', 'cons_att', 'pens', 'pens_att', 'yellow'):
                x[c] = g(c)
            x['tries_c'] = getattr(r, b + 'tries')
            x['lu'] = lu[r.Index][me] if r.Index in lu and len(lu[r.Index]) > me else None
            x['kick'] = float(st[r.Index][me][kick]) - float(st[r.Index][o][kick]) if r.Index in st and st[r.Index][me][kick] is not None and st[r.Index][o][kick] is not None else np.nan
            rows.append(x)
    T = pd.DataFrame(rows)
    T['m'] = T.pf - T.pa
    T['win'] = (T.m > 0) + .5 * (T.m == 0)
    fill = inp['tries']

    def tries(have, pts, day, side):
        if pd.notna(have):
            return have
        return fill.get('%s|%s' % (day, side), (0 if pts < 5 else 1) if pts < 20 else np.nan)  # under 20 points is never four tries
    T['tf'] = [tries(r.tries, r.pf, r.date.date(), r.team) for r in T.itertuples()]
    T['tc'] = [tries(r.tries_c, r.pa, r.date.date(), r.opp) for r in T.itertuples()]
    return inp, M, T, P['p']


def complete(l):
    return isinstance(l, list) and len(l) >= 15 and all(i >= 0 for i in l[:15])


def strength(T):
    """Each side's points for and against v an average leading side, year by year, allowing for opponent and venue."""
    tm = N9 + ['Italy']; n = len(tm); out = {t: {} for t in tm}
    Q = T[T.team.isin(tm) & T.opp.isin(tm) & (T.y >= 2016)]
    for y, g in Q.groupby('y'):
        X = np.zeros((len(g), 2 * n + 2))
        for k, r in enumerate(g.itertuples()):
            X[k, tm.index(r.team)] = X[k, n + tm.index(r.opp)] = X[k, 2 * n + 1] = 1
            X[k, 2 * n] = {'H': 1, 'A': -1, 'N': 0}[r.venue]
        b = np.linalg.solve(X.T @ X + np.diag([3.] * (2 * n) + [0, 0]), X.T @ g.pf.values.astype(float))
        for t in tm:
            if (g.team == t).any():
                out[t][int(y)] = round(float(b[tm.index(t)] - b[n + tm.index(t)]), 1)
    return out


def num(v, d=1):
    v = round(float(v), d)
    return int(v) if v == int(v) else v


def rec(g):
    return dict(n=len(g), w=num(g.win.sum()), e=num(g.pw.sum()), m=num(g.m.mean()) if len(g) else None)


def share(x):
    x = x.dropna()
    return [int((x >= 4).sum()), len(x)]


def stats():
    inp, M, T, PL = load()
    nm = lambda i: ACCENT.get(PL[i][0], PL[i][0])
    dob = lambda i: pd.Timestamp(PL[i][6]) if i >= 0 and PL[i][6] else None
    Q = T[(T.y >= 2016) & T.team.isin(N9) & T.opp.isin(N9)].copy()
    curve = np.polyfit(Q.pw.astype(float), Q.m.astype(float), 3)  # the margin a given pre-match chance usually brings
    Q['x'] = Q.m - np.polyval(curve, Q.pw.astype(float))
    R = Q[Q.date >= SINCE]
    form, S = strength(T), {}
    for t in N9:
        r, q, a = R[R.team == t].sort_values('date'), Q[Q.team == t], T[T.team == t].sort_values('date')
        d = dict(rank=inp['rank'][t], sim=inp['sim'][t], wc=WC[t], strength=form[t])
        d['all'] = rec(r)
        d['venue'] = {v: rec(r[r.venue == v]) for v in 'HAN'}
        d['top4'] = rec(r[r.opp.isin(TOP4)])
        c = r[r.m.abs() <= 7]; d['close'] = rec(c)
        d['h2h'] = {o: dict(rec(g), games=[[str(x.date.date()), x.pf, x.pa, x.venue] for x in g.itertuples()]) for o in N9 if o != t for g in [r[r.opp == o]]}
        d['y2026'] = dict(all=rec(a[a.y == 2026]), nine=rec(q[q.y == 2026]), pf=num(q[q.y == 2026].pf.mean()), pa=num(q[q.y == 2026].pa.mean()))
        d['since24'] = rec(q[q.y >= 2024])
        d['conc4'] = {int(y): share(g.tc) for y, g in q.groupby('y')}
        d['conc4_two'], d['score4_two'] = share(q[q.y >= 2025].tc), share(q[q.y >= 2025].tf)
        k = a[(a.y >= 2024) & a.cons_att.notna()]
        d['kicks'] = [int(k.cons.sum() + k.pens.sum()), int(k.cons_att.sum() + k.pens_att.sum())]
        k = r[r.cons_att.notna()]; d['tee'] = num(((k.cons_att - k.cons) * 2 + (k.pens_att - k.pens) * 3).mean()); d['tee_n'] = len(k)
        k = a[(a.y >= 2024) & a.yellow.notna()]; d['yellow'] = [int(k.yellow.sum()), len(k)]
        k = r[r.kick.notna()]; d['kickmore'], d['kickless'] = rec(k[k.kick > 0]), rec(k[k.kick < 0])
        # who plays: complete line-ups only (see the note at the top)
        l = a[(a.y >= 2024) & a.lu.apply(complete)]; ch, p = [], None
        for x in l.lu:
            if p: ch.append(len(set(x[:15]) - set(p)))
            p = x[:15]
        d['changes'] = num(np.mean(ch)); d['pairs'] = [len({(x[8], x[9]) for x in l.lu}), len(l)]
        g = l[l.date >= '2026-06-01']; c = collections.Counter(i for x in g.lu for i in x if i >= 0)
        reg = [(nm(i), PL[i][3], round((FINAL - dob(i)).days / 365.25, 1)) for i, n in c.items() if n >= .4 * len(g) and dob(i) is not None]
        d['regulars'] = len(reg); d['old'] = sorted([z for z in reg if z[2] >= 33], key=lambda z: -z[2])
        d['age'] = num(np.mean([np.mean([(day - dob(i)).days / 365.25 for i in x[:15] if dob(i) is not None]) for x, day in zip(g.lu, g.date)]))
        g = r[r.lu.apply(complete)]; best = None; tested = 0; d['with'] = {}
        for i, n in collections.Counter(i for x in g.lu for i in x[:15]).items():
            if n >= 10 and len(g) - n >= 10:
                tested += 1; on = np.array([i in x[:15] for x in g.lu]); a1, b1 = g[on], g[~on]
                z = (a1.x.mean() - b1.x.mean()) / np.sqrt(a1.x.var() / len(a1) + b1.x.var() / len(b1))
                d['with'][nm(i)] = [rec(a1), rec(b1)]
                if best is None or z > best[0]: best = (z, i, a1, b1)
        d['key'] = dict(name=nm(best[1]), pos=PL[best[1]][3], on=rec(best[2]), off=rec(best[3]), pts=num(best[2].x.mean() - best[3].x.mean()), tested=tested, z=num(best[0]))
        k = r[(r.m < 0) & r.cons_att.notna()]; d['teelost'] = [int(((k.cons_att - k.cons) * 2 + (k.pens_att - k.pens) * 3 >= -k.m).sum()), len(k)]
        S[t] = d
    # runs that need the whole history
    big = {}
    for a, b in (('Scotland', 'New Zealand'), ('Scotland', 'Ireland'), ('Scotland', 'South Africa'), ('Australia', 'New Zealand'), ('Australia', 'Ireland'), ('Wales', 'New Zealand'), ('Wales', 'Ireland'), ('Wales', 'France'), ('Argentina', 'England'), ('Ireland', 'New Zealand')):
        g = M[((M.home_team == a) & (M.away_team == b)) | ((M.home_team == b) & (M.away_team == a))].sort_values('date', kind='stable')
        m = [(x.home_score - x.away_score) * (1 if x.home_team == a else -1) for x in g.itertuples()]
        run = 0
        while run < len(m) and m[-1 - run] <= 0: run += 1
        big[a + '|' + b] = dict(n=len(m), w=sum(v > 0 for v in m), run=run, last=None if run == len(m) else str(g.date.iloc[len(m) - 1 - run].date()))
    # South Africa, further
    b = T[(T.team == 'South Africa')].sort_values('date'); s = b[b.date >= SINCE]; bok = {}
    c = s[s.lu.apply(complete)]; ten = {}
    for i, g in c.groupby(c.lu.apply(lambda x: x[9])):
        k = g[g.cons_att.notna()]
        if len(g) >= 10: ten[nm(i)] = dict(rec(g), pf=num(g.pf.mean()), kick=[int(k.cons.sum() + k.pens.sum()), int(k.cons_att.sum() + k.pens_att.sum())])
    bok['tens'] = ten
    hi = {'Johannesburg', 'Pretoria', 'Bloemfontein', 'Nelspruit', 'Mbombela'}; v = s[s.opp.isin(N9)]
    bok['ground'] = dict(high=rec(v[(v.venue == 'H') & v.city.isin(hi)]), low=rec(v[(v.venue == 'H') & ~v.city.isin(hi)]), away=rec(v[v.venue != 'H']))
    bok['north'] = rec(s[s.opp.isin(['Ireland', 'France'])]); bok['northgames'] = [[str(x.date.date()), x.opp, x.pf, x.pa] for x in s[s.opp.isin(['Ireland', 'France'])].itertuples()]
    p, ch = None, []
    for x in b[b.y >= 2022].itertuples():
        if complete(x.lu):
            if p: ch.append((len(set(x.lu[:15]) - set(p)), x.win, x.pw))
            p = x.lu[:15]
        else: p = None
    ch = [x for x in ch if x[0] > 8]; bok['rotate'] = [len(ch), round(100 * np.mean([x[1] for x in ch])), round(100 * np.mean([x[2] for x in ch]))]
    bok['halves'] = inp['bok_halves']
    k = R[R.kick.notna() & (R.kick > 0)]; u = R[R.kick.notna() & (R.pw < .5)]
    kick = dict(more=rec(k), under_more=rec(u[u.kick > 0]), under_less=rec(u[u.kick < 0]))
    oth = {y: [sum(S[t]['conc4'].get(y, [0, 0])[k] for t in N9) for k in (0, 1)] for y in YEARS}
    return dict(asof=inp['asof'], teams=S, runs=big, bok=bok, kick=kick, conc4_all=oth, halves=inp['halves'], pools=inp['pools'], tests=int(len(R) / 2))


if __name__ == '__main__':
    json.dump(stats(), open(os.path.join(HERE, 'deepdives.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
