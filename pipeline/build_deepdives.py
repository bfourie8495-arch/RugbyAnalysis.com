"""The deep dives: site/deep-dive/ (rugbyanalysis.com/deep-dive), one page per nation in its own colours and a page
that compares any two. Numbers come from deepdive_stats.py; the findings in WORDS are written by hand around them.

Run it by hand, like build_discipline.py is written: the pages are an edition frozen at deepdive_inputs.json's date,
not part of the daily refresh. For a new edition read every sentence again, because a new number can end a story.
"""
import datetime as dt, html, json, os
import deepdive_stats as ds

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'site', 'deep-dive')
SITE = 'https://rugbyanalysis.com'
N9 = ds.N9
# hero background, hero text, hero highlight, accent for text and marks on cream (each at least 4.5:1), stripe
LOOK = {'South Africa': ('The Springboks', '#006A4E', '#FFFFFF', '#FFB612', '#006747', 'linear-gradient(90deg,#FFB612 0 60%,#FFFFFF 60%)'),
        'New Zealand': ('The All Blacks', '#000000', '#FFFFFF', '#D7DADE', '#111111', 'linear-gradient(90deg,#FFFFFF 0 33%,#A7A8AA 33%)'),
        'Ireland': ('Ireland', '#00703C', '#FFFFFF', '#B8EBCD', '#00703C', 'linear-gradient(90deg,#FFFFFF 0 50%,#9ADBB5 50%)'),
        'France': ('Les Bleus', '#0A2A66', '#FFFFFF', '#A9C2FA', '#1A3D8F', 'linear-gradient(90deg,#0055A4 0 33.3%,#FFFFFF 33.3% 66.6%,#EF4135 66.6%)'),
        'England': ('The Red Rose', '#FFFFFF', '#0B1E3F', '#C8102E', '#C8102E', 'linear-gradient(90deg,#C8102E 0 50%,#0B1E3F 50%)'),
        'Scotland': ('The Thistle', '#0B2341', '#FFFFFF', '#C9B6E8', '#2A4F8F', 'linear-gradient(90deg,#7B5AA6 0 50%,#FFFFFF 50%)'),
        'Australia': ('The Wallabies', '#FFB81C', '#073B22', '#073B22', '#007A3D', 'linear-gradient(90deg,#00843D 0 50%,#073B22 50%)'),
        'Argentina': ('Los Pumas', '#74ACDF', '#0A2240', '#0A2240', '#1F67A5', 'linear-gradient(90deg,#FFFFFF 0 50%,#0A2240 50%)'),
        'Wales': ('Y Dreigiau Cochion', '#C8102E', '#FFFFFF', '#FFFFFF', '#C8102E', 'linear-gradient(90deg,#FFFFFF 0 50%,#00843D 50%)')}
STAGE = {'W': 'Won', 'F': 'Final', 'S': 'Semi', 'Q': 'Quarter', 'P': 'Pool', '-': 'Not in'}
CUPS = [1987 + 4 * i for i in range(10)]
WORD = ['none', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen']
e = html.escape
slug = lambda t: t.lower().replace(' ', '-')


def h(v):
    """37.5 -> 37½: a draw counts as half a win."""
    return (str(int(v)) if int(v) or v == 0 else '') + ('½' if v % 1 else '')


def of(r, join=' from '):
    return h(r['w']) + join + str(r['n'])


def pc(a, b=None):
    v = 100 * a / b if b else a
    return 'over 99%' if 99.5 <= v < 100 else '%d%%' % round(v)


def big(v):
    """Model chances: whole numbers, and one decimal under ten."""
    return '%d%%' % round(v) if v >= 10 else '%.1f%%' % v


def day(s):
    d = dt.date.fromisoformat(s); return '%d %s' % (d.day, d.strftime('%b %Y'))


def words(D):
    S, R, B = D['teams'], D['runs'], D['bok']
    f = {}
    sim = lambda t: S[t]['sim']
    qf = lambda t: sim(t)['top']['QF']
    c4 = lambda t, *ys: tuple(sum(S[t]['conc4'][y][k] for y in ys) for k in (0, 1))

    # ---- South Africa
    t = 'South Africa'; s = S[t]; beh = [x for x in B['halves'] if x['ht'][0] < x['ht'][1]]; lev = [x for x in B['halves'] if x['ht'][0] >= x['ht'][1]]
    lost = sum(x['ft'][0] < x['ft'][1] for x in beh); won = sum(x['ft'][0] > x['ft'][1] for x in lev)
    now, was = c4(t, 2026), c4(t, 2023, 2024, 2025)
    f[t] = dict(h1='Behind at half-time, <em>the Springboks lose</em>',
        lede=f'They trailed at the break in {WORD[len(beh)]} of their {len(B["halves"])} Tests in 2026 and lost all {WORD[lost]}. Level or ahead, they won {WORD[won]} of {WORD[len(lev)]}. The champions of 2019 and 2023 go for a third in a row, which no side has ever done.',
        cards=[('Strength', f'Still the best side point for point', f'Allowing for who they played and where, they were {s["strength"][2026]:.0f} points a Test better than an average leading side in 2026, a shade ahead of France and New Zealand. It was {s["strength"][2025]:.0f} in 2025.'),
               ('Worry', 'The defence sprang a leak', f'Top-nine sides scored four or more tries against them in {now[0]} of {now[1]} Tests in 2026. In the three years before that it was {was[0]} of {was[1]}.'),
               ('The draw', f'New Zealand, at a ground they have never won at', f'Win Pool B and the likeliest quarter-final is New Zealand ({pc(qf(t)["opps"][0][1])}) at Stadium Australia, where South Africa have lost all five Tests they have played. Both semi-finals and the final are there too.'),
               ('Hidden', 'They can win without the kicking game', f'Kick more often than their opponent and they win {of(s["kickmore"], " of ")}. Kick less often and they still win {of(s["kickless"], " of ")}. The other eight win {h(sum(S[o]["kickless"]["w"] for o in N9 if o != t))} of {sum(S[o]["kickless"]["n"] for o in N9 if o != t)} when they kick less.')])

    # ---- New Zealand
    t = 'New Zealand'; s = S[t]
    f[t] = dict(h1=f'{WORD[int(s["h2h"]["Australia"]["w"])].capitalize()} from ten against Australia. <em>{WORD[int(s["h2h"][ "South Africa"]["w"])].capitalize()} from 13 against South Africa.</em>',
        lede=f'That is since July 2022. Win Pool A in 2027 and the model makes South Africa their quarter-final opponent {pc(qf(t)["opps"][0][1])} of the time.',
        cards=[('Strength', 'Nobody scores four tries as often', f'They have done it in {s["score4_two"][0]} of their {s["score4_two"][1]} Tests against the top nine since the start of 2025, the best rate of the nine.'),
               ('Worry', 'Points left on the tee', f'{WORD[s["teelost"][0]].capitalize()} of the {s["teelost"][1]} defeats we hold kicking figures for since July 2022 were by no more than the points they missed from the tee, the 2023 final among them. They miss {s["tee"]} points a Test; only South Africa miss more.'),
               ('World Cup', 'They almost never go out in the last eight', f'{WORD[s["wc"].count("Q")].capitalize()} quarter-final defeat in ten World Cups, to France in Cardiff in 2007. They have reached {WORD[sum(x in "WF" for x in s["wc"])]} finals and won {WORD[s["wc"].count("W")]}.'),
               ('Hidden', 'Eight changes, one defeat nobody saw coming', f'They made eight changes for Cardiff in November 2026 and lost 35–28, their first defeat by Wales since 1953. A week later England beat them 37–12.')])

    # ---- Ireland
    t = 'Ireland'; s = S[t]
    f[t] = dict(h1=f'{WORD[s["wc"].count("Q")].capitalize()} quarter-finals. <em>{WORD[s["wc"].count("Q")].capitalize()} defeats.</em>',
        lede=f'Ireland have never won a World Cup knockout match. Our model has them in the 2027 final more often than anyone, {sim(t)["reach"]["Final"]:.0f}% of the time, because the draw is kind. It has them winning it {sim(t)["win"]:.0f}% of the time, behind South Africa, New Zealand and France.',
        cards=[('The draw', 'The kindest route of any contender', f'Win Pool D and the likeliest quarter-final is Argentina ({pc(qf(t)["opps"][0][1])}). Ireland would be {pc(qf(t)["win"])} to win it. South Africa’s figure for the same stage is {pc(qf("South Africa")["win"])}.'),
               ('The catch', 'Finish second and it is France', f'If Scotland top the pool, Ireland meet France in the round of 16 in {pc(sim(t)["second"]["R16"]["opps"][0][1])} of our runs. That happens about one time in {WORD[round(100 / sim(t)["second_p"])]}.'),
               ('Strength', 'The best side in a tight finish', f'They have won {of(s["close"], " of ")} Tests decided by seven points or fewer since July 2022, the best record of the nine.'),
               ('Worry', 'An old side by the final', f'{WORD[len(s["old"])].capitalize()} of {s["regulars"]} regulars will be 33 or older on 13 November 2027. Only South Africa have more.'),
               ('Hidden', 'New Zealand have had their number since 2023', f'Ireland won the 2022 series in New Zealand. They have lost all {WORD[R["Ireland|New Zealand"]["run"]]} meetings since, starting with the 2023 quarter-final.')])

    assert max(N9, key=lambda o: sim(o)['reach']['Final']) == 'Ireland' and sorted(N9, key=lambda o: -sim(o)['win'])[3] == 'Ireland'

    # ---- France
    t = 'France'; s = S[t]; H, A = s['venue']['H'], s['venue']['A']
    f[t] = dict(h1=f'{of(H)} at home. <em>{of(A).capitalize()} away.</em>',
        lede=f'World number one and Nations Championship winners, but the World Cup is in Australia. The model expected {H["e"]:.0f} wins at home and {A["e"]:.0f} away over that spell, so the gap is bigger than home advantage explains.',
        cards=[('Strength', 'The youngest side among the contenders', f'Their starting XV has averaged {s["age"]} years since June 2026. Ireland and South Africa are both over 30.'),
               ('Worry', 'They let teams score', f'Opponents have scored four or more tries in {s["conc4_two"][0]} of their {s["conc4_two"][1]} Tests against the top nine since the start of 2025. Scotland put 50 points on them in March 2026.'),
               ('The draw', 'The hardest first knockout game of the top six', f'Win Pool E and they still meet Scotland ({pc(sim(t)["top"]["R16"]["opps"][0][1])}) or Ireland ({pc(sim(t)["top"]["R16"]["opps"][1][1])}) in the round of 16. They are {pc(sim(t)["top"]["R16"]["win"])} to get through it; New Zealand are {pc(sim("New Zealand")["top"]["R16"]["win"])}.'),
               ('Hidden', 'The biggest gap is not Dupont’s', f'France have won {of(s["key"]["on"], " of ")} with flanker {s["key"]["name"]} starting and {of(s["key"]["off"], " of ")} without him since July 2022. For Antoine Dupont it is {of(s["with"]["Antoine Dupont"][0], " of ")} and {of(s["with"]["Antoine Dupont"][1], " of ")}.')])

    # ---- England
    t = 'England'; s = S[t]
    f[t] = dict(h1=f'Four wins and a draw in {s["top4"]["n"]} <em>against the world’s top four</em>',
        lede=f'That is since July 2022, and the model expected {s["top4"]["e"]:.0f}. Against the other four sides in the top nine they have won {h(s["all"]["w"] - s["top4"]["w"])} from {s["all"]["n"] - s["top4"]["n"]}.',
        cards=[('Worry', 'Half their Tests come down to one score', f'{s["close"]["n"]} of {s["all"]["n"]} were decided by seven points or fewer, the highest share of the nine. They won ten and drew one.'),
               ('The draw', 'A route that suits them', f'Win Pool F and the likeliest quarter-final is Australia ({pc(qf(t)["opps"][0][1])}), who have won {of(S["Australia"]["venue"]["H"], " of ")} at home against the top nine since July 2022. England are {pc(qf(t)["win"])} to win their quarter-final.'),
               ('World Cup', f'{WORD[sum(x in "WF" for x in s["wc"])].capitalize()} finals, {WORD[s["wc"].count("W")]} title', f'Only New Zealand have played in more finals. England won in 2003 and lost in 1991, 2007 and 2019. In 2023 they lost the semi-final to South Africa by a point.'),
               ('Hidden', '2026 was a step back', f'They were {s["strength"][2025]:.0f} points a Test better than an average leading side in 2025 and {s["strength"][2026]:.0f} better in 2026. No other contender fell as far.')])

    # ---- Scotland
    t = 'Scotland'; s = S[t]; k = [s['h2h'][o] for o in ('South Africa', 'New Zealand', 'Ireland')]
    f[t] = dict(h1=f'They beat England. <em>They don’t beat Ireland.</em>',
        lede=f'Scotland have won {of(s["h2h"]["England"], " of their last ").replace("last 4", "last four").replace("3 of", "three of")} against England and lost {R["Scotland|Ireland"]["run"]} in a row to Ireland. In 2027 it is Ireland who are in their pool.',
        cards=[('The draw', 'Second place means France', f'The model has them second in Pool D {pc(sim(t)["second_p"])} of the time. That usually brings France in the round of 16, where Scotland are {pc(sim(t)["second"]["R16"]["win"])} to win. Top the pool and it is {pc(sim(t)["top"]["R16"]["win"])}.'),
               ('Worry', 'Three sides they have not beaten since 2022', f'Since July 2022 they are {h(sum(x["w"] for x in k))} from {sum(x["n"] for x in k)} against South Africa, New Zealand and Ireland. They have never beaten New Zealand in {R["Scotland|New Zealand"]["n"]} Tests.'),
               ('Strength', 'France are not one of them', f'They have beaten France twice in {WORD[s["h2h"]["France"]["n"]]} since July 2022, including 50–40 in Edinburgh in March 2026.'),
               ('World Cup', 'One quarter-final win, in 1991', f'It was against Western Samoa. They have gone out in the pool at {WORD[s["wc"].count("P")]} of the last four World Cups.')])

    # ---- Argentina
    t = 'Argentina'; s = S[t]; beat = [o for o in N9 if o != t and any(x[1] > x[2] for x in s['h2h'][o]['games'])]
    assert len(beat) == 7 and 'Ireland' not in beat
    f[t] = dict(h1='They have beaten seven of the top nine since 2022. <em>The one left is Ireland.</em>',
        lede=f'And Ireland are who they would most likely meet in the 2027 quarter-final ({pc(qf(t)["opps"][0][1])}, if both win their pools). Argentina are {pc(qf(t)["win"])} to win it.',
        cards=[('History', 'They have done it when it counts', 'Argentina have beaten Ireland in two World Cup knockout games, the 1999 play-off and the 2015 quarter-final. They have lost all five meetings since.'),
               ('Strength', 'No top-nine side in their pool', f'They have Fiji, Spain and Canada. The model has them top {pc(sim(t)["pooltop"])} of the time and in the last eight {pc(sim(t)["reach"]["QF"])}.'),
               ('Worry', 'The defence has gone backwards', f'They conceded four or more tries in {s["conc4"][2024][0]} of {s["conc4"][2024][1]} Tests against the top nine in 2024, then {s["conc4"][2025][0]} of {s["conc4"][2025][1]} in 2025 and {s["conc4"][2026][0]} of {s["conc4"][2026][1]} in 2026.'),
               ('Hidden', 'They do better away than you would think', f'At home they have won {of(s["venue"]["H"], " of ")} since July 2022, when the model expected {s["venue"]["H"]["e"]:.0f}. Away they have won {of(s["venue"]["A"], " of ")}, when it expected {s["venue"]["A"]["e"]:.0f}. The World Cup is away.')])

    # ---- Australia
    t = 'Australia'; s = S[t]; k = [s['h2h'][o] for o in ('New Zealand', 'Ireland', 'France')]
    f[t] = dict(h1='The World Cup hosts <em>keep losing at home</em>',
        lede=f'Australia have won {of(s["venue"]["H"], " of ")} home Tests against the top nine since July 2022. The model expected {s["venue"]["H"]["e"]:.0f}. It gives them a {big(sim(t)["win"])} chance of winning the tournament.',
        cards=[('Worry', 'Three sides they have not beaten since 2022', f'They are {h(sum(x["w"] for x in k))} from {sum(x["n"] for x in k)} against New Zealand, Ireland and France since July 2022. New Zealand are in their pool, and Australia have not beaten them since November 2020.'),
               ('Strength', 'Youth on their side', f'{WORD[len(s["old"])].capitalize()} of {s["regulars"]} regulars will be 33 or older by the final. South Africa have {len(S["South Africa"]["old"])}.'),
               ('Hope', 'They can beat the Springboks', f'{WORD[int(s["h2h"]["South Africa"]["w"])].capitalize()} wins from {WORD[s["h2h"]["South Africa"]["n"]]} since July 2022, more than the model expected, and the latest was 42–38 in Perth in September 2026.'),
               ('Hidden', f'They need {s["key"]["name"]}', f'They have won {of(s["key"]["on"], " of ")} against the top nine with the flanker starting and {of(s["key"]["off"], " of ")} without him since July 2022.')])

    # ---- Wales
    t = 'Wales'; s = S[t]; up = {o: S[o]['strength'][2026] - S[o]['strength'][2025] for o in N9}
    assert max(up, key=up.get) == t and s['since24']['w'] == 1
    f[t] = dict(h1=f'One win in {s["since24"]["n"]} against the top nine. <em>It was the All Blacks.</em>',
        lede='That is since the start of 2024. Wales beat New Zealand 35–28 in Cardiff in November 2026, their first win over them since 1953.',
        cards=[('Hope', 'The biggest improvement of the nine', f'They were {abs(s["strength"][2025]):.0f} points a Test worse than an average leading side in 2025 and {abs(s["strength"][2026]):.0f} worse in 2026. Nobody else moved up as much.'),
               ('Worry', 'Everyone scores four tries', f'Top-nine opponents did it in all {WORD[s["conc4"][2026][1]]} Tests in 2026 and in {s["conc4_two"][0]} of {s["conc4_two"][1]} since the start of 2025.'),
               ('The draw', 'A quarter-final is likelier than not', f'The model has them in the last eight {pc(sim(t)["reach"]["QF"])} of the time. Second in Pool F behind England most likely brings Fiji ({pc(sim(t)["second"]["R16"]["opps"][0][1])}).'),
               ('Hidden', 'The best goal-kickers of the nine', f'They have landed {s["kicks"][0]} of {s["kicks"][1]} since the start of 2024 ({pc(*s["kicks"])}). The trouble is {s["kicks"][1]} shots in all that time; South Africa have had {S["South Africa"]["kicks"][1]}.')])
    return f


# ------------------------------------------------------------------ drawing
def years_chart(S, t, other=None):
    """Strength by year: this side thick, the rest grey."""
    W, H, L, Rr, T, Bm = 700, 380, 50, 100, 16, 40
    lo, hi = -21, 19
    X = lambda y: L + (y - 2016) * (W - L - Rr) / 10
    Y = lambda v: T + (hi - v) * (H - T - Bm) / (hi - lo)
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{e(t)}: points a Test better or worse than an average leading side, 2016 to 2026">']
    for v, lab in ((10, '+10'), (0, '0'), (-10, '−10')):
        o.append(f'<line x1="{L}" x2="{W - Rr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{"#B9B2A0" if v == 0 else "#E8E2D4"}"/>')
        o.append(f'<text x="{L - 8}" y="{Y(v) + 6:.1f}" class="ax" text-anchor="end">{lab}</text>')
    for y in range(2016, 2027, 2):
        o.append(f'<text x="{X(y):.1f}" y="{H - 6}" class="ax" text-anchor="middle">{y}</text>')

    def path(n):
        d, pen = '', 'M'
        for y in ds.YEARS:
            v = S[n]['strength'].get(y)
            if v is None: continue
            d += f'{pen}{X(y):.1f} {Y(v):.1f}'; pen = 'L'
        return d
    for n in N9:
        if n != t: o.append(f'<path d="{path(n)}" fill="none" stroke="#CFCABC" stroke-width="1.5"/>')
    o.append(f'<path d="{path(t)}" fill="none" stroke="var(--t)" stroke-width="3" stroke-linejoin="round"/>')
    last = S[t]['strength'][2026]
    for y in ds.YEARS:
        v = S[t]['strength'].get(y)
        if v is not None:
            o.append(f'<circle cx="{X(y):.1f}" cy="{Y(v):.1f}" r="{6 if y == 2026 else 4.5}" fill="var(--t)" stroke="#FFFDF8" stroke-width="2"/>'
                     f'<circle cx="{X(y):.1f}" cy="{Y(v):.1f}" r="22" fill="transparent" tabindex="0" data-tip="{y}: {"+" if v >= 0 else "−"}{abs(v)} points a Test"/>')
    o.append(f'<text x="{X(2026) + 12:.1f}" y="{Y(last) + 6:.1f}" class="big">{"+" if last >= 0 else "−"}{abs(last):.1f}</text></svg>')
    return ''.join(o)


def squares(g, t, o):
    out = []
    for d, a, b, v in g['games']:
        r = 'w' if a > b else 'l' if a < b else 'd'
        lab = f'{day(d)}: {t} {a}–{b} {o}' + ({'H': ' (home)', 'A': ' (away)', 'N': ' (neutral)'}[v])
        out.append(f'<i class="{r}" tabindex="0" data-tip="{e(lab)}">{r.upper()}</i>')
    return ''.join(out)


def tries_chart(D, t):
    s, al = D['teams'][t]['conc4'], D['conc4_all']; ys = [y for y in range(2019, 2027)]
    o = ['<div class="cols" role="img" aria-label="Share of Tests each year in which they conceded four or more tries">']
    for y in ys:
        k = s.get(y)
        if not k or k[1] < 5:
            o.append(f'<div><b class="na">{"–" if not k else str(k[0]) + "/" + str(k[1])}</b><span></span><small>{y}</small></div>'); continue
        ot = (al[y][0] - k[0], al[y][1] - k[1])
        o.append(f'<div tabindex="0" data-tip="{y}: {k[0]} of {k[1]} Tests. The other eight: {pc(*ot)}"><b>{pc(*k)}</b><span><i style="height:{100 * k[0] / k[1]:.0f}%"></i><u style="bottom:{100 * ot[0] / ot[1]:.0f}%"></u></span><small>{y}</small></div>')
    return ''.join(o) + '</div>'


CSS = """
:root{--navy:#10213A;--gold:#C9A24B;--cream:#F4EFE4;--ink:#10213A;--ink2:#4A5568;--line:#E2DCCD;--card:#FFFDF8;--grey:#B9BDC7;--t:#85601B}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--cream);color:var(--ink);font:400 16px/1.5 Figtree,system-ui,sans-serif}
a{color:inherit}main,.in{max-width:760px;margin:0 auto;padding:0 16px}main{padding-bottom:48px}
.brand{display:flex;align-items:center;gap:10px;text-decoration:none;font:700 20px/1 Poppins,sans-serif;padding:14px 0}.brand img{width:36px;height:36px;border-radius:9px}
.top{background:var(--cream)}.top .in{display:flex;justify-content:space-between;align-items:center;gap:12px}.top .cmp{font:600 14px Poppins,sans-serif;text-decoration:none;border:1px solid var(--line);background:var(--card);border-radius:999px;padding:11px 16px;white-space:nowrap}
.hero{background:var(--hb);color:var(--ht)}.hero .st{height:8px;background:var(--stripe)}.hero .in{padding-top:30px;padding-bottom:30px}
.hero .who{display:flex;align-items:center;gap:10px;font:700 15px/1.2 Poppins,sans-serif}.hero .who img{width:34px;height:24px;object-fit:cover;border-radius:4px;box-shadow:0 0 0 1px rgba(0,0,0,.18)}
h1{font:800 38px/1.12 Poppins,sans-serif;margin:18px 0 12px;letter-spacing:-.02em;text-wrap:balance}h1 em{font-style:normal;color:var(--hh)}
.hero p{margin:0;font-size:18px;line-height:1.5;max-width:62ch}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:var(--line);border:1px solid var(--line);border-radius:14px;overflow:hidden;margin:20px 0 0}
.tiles div{background:var(--card);padding:14px}.tiles b{display:block;font:800 28px/1.1 Poppins,sans-serif;font-variant-numeric:tabular-nums}.tiles span{display:block;font-size:14px;line-height:1.35;color:var(--ink2);margin-top:4px}
h2{font:700 23px/1.25 Poppins,sans-serif;margin:44px 0 6px;letter-spacing:-.01em;text-wrap:balance}h2 em{font-style:normal;color:var(--t)}main>p,section>p{margin:0 0 12px;color:var(--ink2);max-width:66ch}p b{color:var(--ink)}
.cards{display:grid;gap:10px;margin-top:14px}.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px}
.card .tag{font:600 14px/1.2 Poppins,sans-serif;color:var(--t)}.card h3{font:700 18px/1.3 Poppins,sans-serif;margin:6px 0 4px}.card p{margin:0;color:var(--ink2)}
.panel{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;margin-top:12px}.panel svg{display:block;width:100%;height:auto;overflow:visible}
.ax{font:500 14px Figtree,sans-serif;fill:#5B6472}.big{font:800 22px Poppins,sans-serif;fill:var(--ink)}.key{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:14px;color:var(--ink2);margin-top:10px}.key i{display:inline-block;width:18px;height:4px;border-radius:2px;background:var(--t);vertical-align:middle;margin-right:7px}.key i.g{background:#CFCABC}.key i.u{height:3px;background:var(--ink)}
.h2h{display:grid;gap:0}.h2h>div{display:grid;grid-template-columns:150px 1fr auto;gap:12px;align-items:center;padding:10px 0;border-top:1px solid var(--line)}.h2h>div:first-child{border-top:0}
.nm{display:flex;align-items:center;gap:9px;font:600 15px/1.2 Poppins,sans-serif}.nm img{width:24px;height:17px;object-fit:cover;border-radius:3px;box-shadow:0 0 0 1px rgba(0,0,0,.12)}
.sq{display:flex;flex-wrap:wrap;gap:3px}.sq i{width:22px;height:22px;border-radius:5px;display:grid;place-items:center;font:700 12px/1 Poppins,sans-serif;font-style:normal;cursor:default}.sq .w{background:var(--t);color:#fff}.sq .l{background:#fff;color:var(--ink2);box-shadow:inset 0 0 0 1.5px var(--grey)}.sq .d{background:var(--grey);color:var(--ink)}
.h2h .n{text-align:right;font:700 16px/1.2 Poppins,sans-serif;font-variant-numeric:tabular-nums;white-space:nowrap}.h2h .n small{display:block;font:400 14px/1.3 Figtree,sans-serif;color:var(--ink2)}
.cols{display:flex;gap:8px;align-items:flex-end}.cols>div{flex:1;text-align:center;min-width:0}.cols b{font:700 15px/1.4 Poppins,sans-serif;font-variant-numeric:tabular-nums}.cols .na{color:var(--ink2);font-weight:500}.cols span{display:block;position:relative;height:150px;border-bottom:1px solid #B9B2A0}.cols span i{position:absolute;left:12%;right:12%;bottom:0;background:var(--t);border-radius:4px 4px 0 0}.cols span u{position:absolute;left:0;right:0;height:3px;background:var(--ink);box-shadow:0 0 0 1.5px var(--card)}.cols small{display:block;font-size:14px;color:var(--ink2);margin-top:5px}
.cups{display:grid;grid-template-columns:repeat(10,1fr);gap:5px}.cups div{border-radius:9px;padding:10px 2px;text-align:center;border:1.5px solid var(--line);background:#fff}.cups b{display:block;font:700 14px/1.2 Poppins,sans-serif}.cups small{font-size:14px;color:var(--ink2)}.cups .W{background:var(--t);border-color:var(--t);color:#fff}.cups .W small{color:#fff}.cups .F,.cups .S{border-color:var(--t)}
.road{display:grid;gap:10px}.road div{display:grid;grid-template-columns:150px 1fr 52px;gap:12px;align-items:center}.road span{font:600 15px Poppins,sans-serif}.road u{display:block;height:14px;border-radius:4px;background:#E8E2D4;overflow:hidden;text-decoration:none}.road u i{display:block;height:100%;background:var(--t);border-radius:0 4px 4px 0}.road b{font:700 16px Poppins,sans-serif;text-align:right;font-variant-numeric:tabular-nums}
.tw{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:14px;margin-top:12px}table{width:100%;border-collapse:collapse;font-size:15px;font-variant-numeric:tabular-nums}th{font:600 14px/1.25 Poppins,sans-serif;color:var(--ink2);text-align:right;padding:12px 10px 8px;vertical-align:bottom}td{padding:10px;text-align:right;border-top:1px solid var(--line);white-space:nowrap}th:first-child,td:first-child{text-align:left}td:first-child{font:600 15px Poppins,sans-serif}tr.me td{color:var(--t);font-weight:700}td small{display:block;font-size:14px;color:var(--ink2)}td .res{display:inline-grid;place-items:center;width:22px;height:22px;border-radius:5px;font:700 12px/1 Poppins,sans-serif;margin-left:8px}
.res.w{background:var(--t);color:#fff}.res.l{background:#fff;color:var(--ink2);box-shadow:inset 0 0 0 1.5px var(--grey)}
.nations{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:14px}.nations a{text-decoration:none;border-radius:14px;overflow:hidden;background:var(--b);color:var(--c);box-shadow:inset 0 0 0 1px rgba(16,33,58,.12)}.nations a>i{display:block;height:6px;background:var(--s)}.nations a>div{padding:14px}.nations b{display:flex;align-items:center;gap:8px;font:700 17px/1.2 Poppins,sans-serif}.nations img{width:26px;height:18px;object-fit:cover;border-radius:3px;box-shadow:0 0 0 1px rgba(0,0,0,.18)}.nations span{display:block;font-size:15px;line-height:1.4;margin-top:8px}
.btn{display:flex;align-items:center;justify-content:space-between;gap:12px;text-decoration:none;border-radius:14px;padding:15px 18px;margin-top:12px;font:600 16px/1.3 Poppins,sans-serif;background:var(--navy);color:var(--cream)}.btn small{display:block;font:400 15px/1.4 Figtree,sans-serif;color:#C8D0DE}
details{margin-top:12px}summary{cursor:pointer;font:600 15px Poppins,sans-serif;padding:12px 0;min-height:44px}details p,details li{color:var(--ink2);font-size:15px}
footer{margin-top:36px;font-size:14px;color:var(--ink2)}:focus-visible{outline:3px solid var(--gold);outline-offset:2px}
#tip{position:fixed;z-index:9;pointer-events:none;background:var(--navy);color:var(--cream);font-size:14px;line-height:1.35;padding:8px 11px;border-radius:8px;max-width:240px;opacity:0;transition:opacity .12s}#tip.on{opacity:1}
@media(max-width:600px){h1{font-size:30px}.hero p{font-size:17px}.hero .in{padding-top:22px;padding-bottom:24px}.tiles{grid-template-columns:1fr 1fr}h2{font-size:21px;margin-top:38px}.h2h>div{grid-template-columns:1fr auto;gap:6px 10px}.h2h .sq{grid-column:1/-1;grid-row:2}.cups{grid-template-columns:repeat(5,1fr)}.nations{grid-template-columns:1fr 1fr}.road div{grid-template-columns:104px 1fr 46px}.cols{gap:4px}.cols b{font-size:14px}.panel{padding:14px 12px}.ax{font-size:25px}.big{font-size:32px}th,td{padding-left:7px;padding-right:7px}table{font-size:14px}td:first-child{font-size:14px;white-space:normal}.brand{font-size:18px}.top .cmp{padding:11px 13px}.hs{display:none}.nations b{font-size:16px}.nations a>div{padding:12px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
"""
TIP = """<div id="tip" role="status"></div><script>
(function(){var t=document.getElementById('tip');function show(e){var n=e.target.closest&&e.target.closest('[data-tip]');if(!n){t.className='';return}t.textContent=n.dataset.tip;t.className='on';var r=n.getBoundingClientRect(),w=t.offsetWidth,x=Math.max(8,Math.min(innerWidth-w-8,r.left+r.width/2-w/2)),y=r.top-t.offsetHeight-8;t.style.left=x+'px';t.style.top=(y<8?r.bottom+8:y)+'px'}
['pointerover','focusin','click'].forEach(function(k){document.addEventListener(k,show)});addEventListener('scroll',function(){t.className=''},{passive:true})})()
</script>"""


def head(title, desc, path, img):
    return f"""<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}"><link rel="canonical" href="{SITE}{path}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="article"><meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/deep-dive/img/{img}.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="180x180" href="/logo/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400..700&family=Poppins:wght@600;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head>"""


def bar(link=True):
    return '<header class="top"><div class="in"><a class="brand" href="/"><img src="/logo/icon-180.png" alt="">RugbyAnalysis</a>' + ('<a class="cmp" href="/deep-dive/">All nine nations</a>' if link else '') + '</div></header>'


def flag(t):
    return f'<img src="/deep-dive/img/flag-{slug(t)}.png" alt="">'


def plain(s):
    return html.unescape(s.replace('<em>', '').replace('</em>', ''))


def nations(W, skip=None):
    return '<div class="nations">' + ''.join(f'<a href="/deep-dive/{slug(t)}" style="--b:{LOOK[t][1]};--c:{LOOK[t][2]};--s:{LOOK[t][5]}"><i></i><div><b>{flag(t)}{e(t)}</b><span>{plain(W[t]["h1"])}</span></div></a>' for t in N9 if t != skip) + '</div>'


NOTES = """<details><summary>How these numbers are worked out</summary><ul>
<li>Men’s Tests to 31 December 2026. “The top nine” are the top nine in World Rugby’s rankings on that date: France, Ireland, New Zealand, South Africa, England, Scotland, Argentina, Australia and Wales. Unless it says otherwise, records count Tests between those nine only.</li>
<li>“Since July 2022” starts with that month’s tours. A draw counts as half a win.</li>
<li>Expected wins add up the chance our model gave a side before each Test, from ranking points and home advantage. More wins than expected means they beat their ranking.</li>
<li>Points better than an average leading side: every score that year between the top nine and Italy, allowing for the opponent and the venue. South Africa played no Tests in 2020.</li>
<li>World Cup chances: one million plays of the 2027 tournament. Each side is rated on its scores over the last four years, with recent Tests counting more and the opponent and venue allowed for, and Australia get home advantage. Predicting past Tests from what was known ten months earlier, it has beaten ranking points, which our match picks use, over the 1,678 since the World Cup began in 1987. It knows nothing about injuries or squads. These are estimates, not betting advice.</li>
<li>Regulars are players in at least 40% of a side’s matchday squads since June 2026, and ages are on the day of the final, 13 November 2027.</li>
<li>Kicking counts cover the Tests we hold full match statistics for, about half of those since July 2022.</li></ul></details>"""


def nation_page(D, W, t):
    S = D['teams']; s, w = S[t], W[t]; nick, hb, ht, hh, ac, stripe = LOOK[t]; sm = s['sim']
    rank = s['rank']['pos']
    H = [head(f'{t}: {plain(w["h1"])} | RugbyAnalysis', plain(w['lede']), f'/deep-dive/{slug(t)}', slug(t)),
         f'<body style="--t:{ac};--hb:{hb};--ht:{ht};--hh:{hh};--stripe:{stripe}">', bar(),
         f'<div class="hero"><div class="st"></div><div class="in"><div class="who">{flag(t)}{e(t)}{"" if nick == t else ", " + e(nick)}</div><h1>{w["h1"]}</h1><p>{w["lede"]}</p></div></div><main>',
         f'<div class="tiles"><div><b>{rank}{ {1: "st", 2: "nd", 3: "rd"}.get(rank, "th")}</b><span>in World Rugby’s rankings</span></div><div><b>{of(s["all"], "/")}</b><span>won against the top nine since July 2022</span></div><div><b>{big(sm["reach"]["SF"])}</b><span>to reach the 2027 semi-finals</span></div><div><b>{big(sm["win"])}</b><span>to win the 2027 World Cup</span></div></div>']
    H.append('<h2>What stands out</h2><div class="cards">' + ''.join(f'<div class="card"><div class="tag">{e(a)}</div><h3>{b}</h3><p>{c}</p></div>' for a, b, c in w['cards']) + '</div>')
    if t == 'South Africa': H.append(bok_halves(D))
    # ten years
    v = s['strength']; best = max(v, key=v.get); worst = min(v, key=v.get); pos = 1 + sum(S[o]['strength'][2026] > v[2026] for o in N9)
    sg = lambda x: ('+' if x >= 0 else '−') + '%.1f' % abs(x)
    H.append(f'<h2>{"Best of the nine" if pos == 1 else ["", "", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth", "Ninth"][pos] + " of the nine"} in 2026, <em>{"at their peak" if best == 2026 else "down from " + str(best)}</em></h2><p>Points a Test better or worse than an average leading side, after allowing for the opponent and the venue. Their best year was {best} ({sg(v[best])}) and their worst {worst} ({sg(v[worst])}).</p><div class="panel">{years_chart(S, t)}<div class="key"><span><i></i>{e(t)}</span><span><i class="g"></i>The other eight</span><span>0 is an average leading side</span></div></div>')
    # head to head
    r = sorted(s['h2h'].items(), key=lambda x: -(x[1]['w'] / x[1]['n'])); q = [(o, g['w'] - g['e']) for o, g in r if g['n'] >= 3]; lo, hi = min(q, key=lambda x: x[1]), max(q, key=lambda x: x[1])
    assert hi[1] > 0 > lo[1]  # if a side ever beats or misses its number against everyone, this heading needs new words
    line = f'Better than expected against {e(hi[0])}, <em>worse against {e(lo[0])}</em>'
    H.append(f'<h2>{line}</h2><p>Every Test against the top nine since July 2022, oldest first. “Expected” is the number of wins the model’s pre-match chances add up to.</p><div class="panel h2h">' + ''.join(f'<div><div class="nm">{flag(o)}{e(o)}</div><div class="sq">{squares(g, t, o)}</div><div class="n">{of(g, " of ")}<small>expected {g["e"]}</small></div></div>' for o, g in r) + '</div>')
    # tries conceded
    k = s['conc4']; n26, before = k[2026], [sum(k[y][i] for y in (2023, 2024, 2025)) for i in (0, 1)]
    a, b = n26[0] / n26[1], before[0] / before[1]; word = 'more often' if a > b + .05 else 'less often' if a < b - .05 else 'about as often'
    H.append(f'<h2>Conceding four tries <em>{word} than before</em></h2><p>The share of Tests against the top nine in which they let in four or more tries: {n26[0]} of {n26[1]} in 2026, against {before[0]} of {before[1]} in 2023 to 2025. The black line is the other eight sides.</p><div class="panel">{tries_chart(D, t)}<div class="key"><span><i></i>{e(t)}</span><span><i class="u"></i>The other eight</span></div></div>')
    if t == 'South Africa': H.append(bok_more(D))
    # world cups
    c = s['wc']; wins, fin = c.count('W'), sum(x in 'WF' for x in c)
    line = f'{WORD[wins].capitalize()} World Cup{"" if wins == 1 else "s"} from {WORD[fin]} final{"" if fin == 1 else "s"}' if wins else (f'{WORD[fin].capitalize()} finals, <em>no title yet</em>' if fin else f'{WORD[c.count("S")].capitalize()} semi-final{"" if c.count("S") == 1 else "s"}, <em>no final yet</em>' if 'S' in c else 'Never past <em>the quarter-final</em>')
    H.append(f'<h2>{line}</h2><p>How far they got each time.</p><div class="cups">' + ''.join(f'<div class="{x if x != "-" else "N"}"><small>{y}</small><b>{STAGE[x]}</b></div>' for y, x in zip(CUPS, c)) + '</div>')
    # 2027
    pool = [x.replace('United States', 'the United States') for x in D['pools'][sm['pool']] if x != t]; top = sm['top']
    H.append(f'<h2>2027: <em>{big(sm["reach"]["QF"])} to make the quarter-finals</em></h2><p>Pool {sm["pool"]}, with {", ".join(pool[:-1])} and {pool[-1]}. They top it {pc(sm["pooltop"])} of the time in our million plays of the tournament. If they do, the likeliest quarter-final is {top["QF"]["opps"][0][0]} ({pc(top["QF"]["opps"][0][1])}), and they are {pc(top["QF"]["win"])} to win whichever quarter-final they get.</p><div class="panel road">' + ''.join(f'<div><span>{lab}</span><u><i style="width:{sm["reach"][key] if key != "win" else sm["win"]}%"></i></u><b>{big(sm["reach"][key] if key != "win" else sm["win"])}</b></div>' for lab, key in (('Quarter-final', 'QF'), ('Semi-final', 'SF'), ('Final', 'Final'), ('Winners', 'win'))) + '</div>')
    # age
    old = s['old']
    H.append(f'<h2>{WORD[len(old)].capitalize()} of {s["regulars"]} regulars <em>will be 33 or older</em></h2><p>Age on the day of the 2027 final. The starting XV has averaged {s["age"]} since June 2026. Being older is not a problem by itself: across these nine sides since 2016 the age of the XV tells you almost nothing about the result.</p><div class="tw"><table><thead><tr><th>Player</th><th>Position</th><th>Age at the final</th></tr></thead><tbody>' + ''.join(f'<tr><td>{e(n)}</td><td>{e(p)}</td><td>{a:.1f}</td></tr>' for n, p, a in old) + '</tbody></table></div>')
    # one more
    y = s['key']
    H.append(f'<h2>Results move most with <em>{e(y["name"])}</em></h2><p>{of(y["on"], " of ").capitalize()} won with him starting, {of(y["off"], " of ")} without, against the top nine since July 2022. After allowing for the opponent and venue, that is {y["pts"]:.0f} points a Test. Treat it as a clue, not proof: we tested {y["tested"]} players with at least ten Tests each way, and the biggest gap of any list owes something to luck.</p>')
    vs = top['QF']['opps'][0][0]
    vs = vs if vs in S else [o for o in N9 if o != t][0]
    H.append(f'<a class="btn" href="/deep-dive/?a={slug(t)}&amp;b={slug(vs)}"><span>Compare {e(t)} with {e(vs)}<small>Their likeliest quarter-final, or pick any other side</small></span><span aria-hidden="true">&rarr;</span></a><h2>The other eight</h2>{nations(W, t)}{NOTES}<footer>Published 31 December 2026. RugbyAnalysis is independent and not connected to any union. <a href="/privacy">Privacy</a></footer></main>{TIP}</body></html>')
    return ''.join(H)


def bok_halves(D):
    rows = ''
    for x in D['bok']['halves']:
        (a, b), (c, d) = x['ht'], x['ft']; r = 'w' if c > d else 'l'; m = a - b
        rows += f'<tr{" class=me" if a < b else ""}><td>{x["date"]} {e(x["opp"])}</td><td>{a}–{b}</td><td class=hs>{"level" if m == 0 else ("+" if m > 0 else "−") + str(abs(m))}</td><td>{c}–{d}<span class="res {r}">{r.upper()}</span></td></tr>'
    f1 = [sum(x['ht'][0] for x in D['bok']['halves'] if x['ht'][0] < x['ht'][1]), sum(x['ht'][1] for x in D['bok']['halves'] if x['ht'][0] < x['ht'][1])]
    f2 = [sum(x['ft'][k] - x['ht'][k] for x in D['bok']['halves'] if x['ht'][0] < x['ht'][1]) for k in (0, 1)]
    return f'<h2>They win the second half anyway. <em>It has not been enough.</em></h2><p>In the four Tests they trailed, South Africa lost the first halves {f1[0]}–{f1[1]} and won the second halves {f2[0]}–{f2[1]}. Four Tests is a small sample, so treat it as a warning light rather than a rule.</p><div class="tw"><table><thead><tr><th>2026</th><th>Half-time</th><th class=hs>Lead</th><th>Full-time</th></tr></thead><tbody>{rows}</tbody></table></div>'


def bok_more(D):
    B, S = D['bok'], D['teams']; s = S['South Africa']; ten = B['tens']; g = B['ground']
    a, p, l = ten['Sacha Feinberg-Mngomezulu'], ten['Handré Pollard'], ten['Manie Libbok']
    out = f'<h2>The fly-half choice: <em>points or kicks</em></h2><p>With Sacha Feinberg-Mngomezulu starting at 10 they score {a["pf"]:.0f} points a Test; with Handré Pollard, {p["pf"]:.0f}. But the goal-kicking goes from {pc(*p["kick"])} to {pc(*a["kick"])}. All Tests since July 2022. The fixtures were about as hard, but Feinberg-Mngomezulu’s starts all came from 2024 on and Pollard’s go back to 2022, so the team around them changed too.</p><div class="tw"><table><thead><tr><th>Starting 10</th><th>Won</th><th>Points</th><th>Kicks</th></tr></thead><tbody>' + ''.join(f'<tr><td>{e(n.split()[-1])}</td><td>{of(x, " of ")}<small>expected {x["e"]}</small></td><td>{x["pf"]}</td><td>{pc(*x["kick"])}</td></tr>' for n, x in sorted(ten.items(), key=lambda z: -z[1]['w'] / z[1]['n'])) + '</tbody></table></div>'
    k = sorted(N9, key=lambda t: -S[t]['tee'])
    out += f'<h2>Nobody leaves <em>more points on the tee</em></h2><p>Points missed from conversions and penalties, per Test against the top nine since July 2022. It improved in 2026, but {WORD[s["teelost"][0]]} of their defeats in that time were by no more than the points they missed.</p><div class="panel road">' + ''.join(f'<div{"" if t == "South Africa" else " style=--t:#B9BDC7"}><span>{e(t)}</span><u><i style="width:{100 * S[t]["tee"] / 3.2:.0f}%"></i></u><b>{S[t]["tee"]:.1f}</b></div>' for t in k) + '</div>'
    n = B['north']
    out += f'<h2>Ireland and France: <em>{of(n)}</em></h2><p>The model expected {n["e"]:.0f} wins since July 2022. All seven defeats were by six points or fewer. If South Africa win their pool, France are their likeliest semi-final in 2027 and Ireland their likeliest final.</p><div class="panel sq">' + ''.join(f'<i class="{"w" if x > y else "l"}" tabindex="0" data-tip="{day(d)}: South Africa {x}–{y} {e(o)}">{"W" if x > y else "L"}</i>' for d, o, x, y in B['northgames']) + '</div>'
    out += f'<h2>Three worries <em>that don’t hold up</em></h2><div class="cards"><div class="card"><h3>“They need altitude”</h3><p>At home on the Highveld they have won {of(g["high"], " of ")} against the top nine since July 2022, by {g["high"]["m"]:.0f} points a Test. Away and on neutral grounds it is {of(g["away"], " of ")}, by {g["away"]["m"]:.0f}.</p></div><div class="card"><h3>“They change the team too much”</h3><p>They do change it most: {s["changes"]:.0f} starters a Test since 2024, and {s["pairs"][0]} different half-back pairs in {s["pairs"][1]} Tests. But after more than eight changes they have still won {B["rotate"][1]}% of {B["rotate"][0]} Tests since 2022, against {B["rotate"][2]}% expected.</p></div><div class="card"><h3>“They are too old”</h3><p>They have the most regulars who will be 33 or older. Across these nine sides since 2016, though, older teams have won just as often as their ranking said they should. The risk is losing several of them to injury at once.</p></div></div>'
    return out


# ------------------------------------------------------------------ the compare page
def measures(D):
    """(label, note, value for sorting, text, better = +1 higher / -1 lower / 0 neither) for each side."""
    S = D['teams']; row = []
    def add(key, label, note, val, txt, better): row.append(dict(k=key, l=label, n=note, b=better, v={slug(t): round(val(S[t]), 4) for t in N9}, x={slug(t): txt(S[t]) for t in N9}))
    rate = lambda r: r['w'] / r['n']
    add('win', 'Chance of winning the 2027 World Cup', 'our model', lambda s: s['sim']['win'], lambda s: big(s['sim']['win']), 1)
    add('sf', 'Chance of a 2027 semi-final', 'our model', lambda s: s['sim']['reach']['SF'], lambda s: big(s['sim']['reach']['SF']), 1)
    add('rank', 'World Rugby ranking', '31 December 2026', lambda s: s['rank']['pos'], lambda s: str(s['rank']['pos']), -1)
    add('all', 'Won against the top nine', 'since July 2022', lambda s: rate(s['all']), lambda s: pc(s['all']['w'], s['all']['n']), 1)
    add('exp', 'Wins above expected', 'since July 2022', lambda s: s['all']['w'] - s['all']['e'], lambda s: ('+' if s['all']['w'] >= s['all']['e'] else '−') + '%.1f' % abs(s['all']['w'] - s['all']['e']), 1)
    add('top4', 'Won against the top four', 'since July 2022', lambda s: rate(s['top4']), lambda s: of(s['top4'], '/'), 1)
    add('str', 'Points better than average', '2026', lambda s: s['strength'][2026], lambda s: ('+' if s['strength'][2026] >= 0 else '−') + '%.1f' % abs(s['strength'][2026]), 1)
    add('home', 'Won at home', 'top nine, since July 2022', lambda s: rate(s['venue']['H']), lambda s: pc(s['venue']['H']['w'], s['venue']['H']['n']), 1)
    add('away', 'Won away', 'top nine, since July 2022', lambda s: rate(s['venue']['A']), lambda s: pc(s['venue']['A']['w'], s['venue']['A']['n']), 1)
    add('close', 'One-score Tests won', 'since July 2022', lambda s: rate(s['close']), lambda s: of(s['close'], '/'), 1)
    add('score4', 'Scored four or more tries', 'Tests since 2025', lambda s: s['score4_two'][0] / s['score4_two'][1], lambda s: pc(*s['score4_two']), 1)
    add('conc4', 'Conceded four or more tries', 'Tests since 2025', lambda s: s['conc4_two'][0] / s['conc4_two'][1], lambda s: pc(*s['conc4_two']), -1)
    add('kick', 'Goal-kicking', 'all Tests since 2024', lambda s: s['kicks'][0] / s['kicks'][1], lambda s: pc(*s['kicks']), 1)
    add('yel', 'Yellow cards a Test', 'since 2024', lambda s: s['yellow'][0] / s['yellow'][1], lambda s: '%.2f' % (s['yellow'][0] / s['yellow'][1]), -1)
    add('chg', 'Changes to the XV each Test', 'since 2024', lambda s: s['changes'], lambda s: '%.1f' % s['changes'], 0)
    add('age', 'Average age of the XV', 'since June 2026', lambda s: s['age'], lambda s: '%.1f' % s['age'], 0)
    add('old', 'Regulars 33 or older by the final', '13 November 2027', lambda s: len(s['old']), lambda s: f'{len(s["old"])}/{s["regulars"]}', 0)
    add('qf', 'World Cup quarter-finals won', '1987 to 2023', lambda s: sum(x in 'WFS' for x in s['wc']) / max(1, sum(x in 'WFSQ' for x in s['wc'])), lambda s: f'{sum(x in "WFS" for x in s["wc"])}/{sum(x in "WFSQ" for x in s["wc"])}', 1)
    return row


COMPARE_JS = r"""
const D=__D__,$=i=>document.getElementById(i),A=$('a'),B=$('b'),N=Object.keys(D.t);
const fl=t=>'<img src="/deep-dive/img/flag-'+t+'.png" alt="">';
N.forEach(t=>{for(const s of[A,B])s.add(new Option(D.t[t].n,t))});
const q=new URLSearchParams(location.search);A.value=N.includes(q.get('a'))?q.get('a'):'south-africa';B.value=N.includes(q.get('b'))&&q.get('b')!==A.value?q.get('b'):A.value==='new-zealand'?'south-africa':'new-zealand';
function chart(a,b){const W=700,H=380,L=50,R=innerWidth<=600?165:130,T=16,M=40,lo=-21,hi=19,X=y=>L+(y-2016)*(W-L-R)/10,Y=v=>T+(hi-v)*(H-T-M)/(hi-lo);
 const p=t=>{let d='',k='M';for(let y=2016;y<2027;y++){const v=D.t[t].s[y];if(v==null)continue;d+=k+X(y).toFixed(1)+' '+Y(v).toFixed(1);k='L'}return d};
 let o='<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Points a Test better or worse than an average leading side, 2016 to 2026: '+D.t[a].n+' and '+D.t[b].n+'">';
 for(const [v,l] of [[10,'+10'],[0,'0'],[-10,'−10']])o+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+Y(v)+'" y2="'+Y(v)+'" stroke="'+(v?'#E8E2D4':'#B9B2A0')+'"/><text class="ax" text-anchor="end" x="'+(L-8)+'" y="'+(Y(v)+6)+'">'+l+'</text>';
 for(let y=2016;y<2027;y+=2)o+='<text class="ax" text-anchor="middle" x="'+X(y)+'" y="'+(H-6)+'">'+y+'</text>';
 let ya=Y(D.t[a].s[2026]),yb=Y(D.t[b].s[2026]);const gap=innerWidth<=600?30:22;if(Math.abs(ya-yb)<gap){const m=(ya+yb)/2,s=ya<=yb?-1:1;ya=m+s*gap/2;yb=m-s*gap/2}
 for(const [t,c,dash,ly] of [[b,D.t[b].c,'7 6',yb],[a,D.t[a].c,'',ya]]){o+='<path d="'+p(t)+'" fill="none" stroke="'+c+'" stroke-width="3" stroke-linejoin="round" stroke-dasharray="'+dash+'"/>';
  for(let y=2016;y<2027;y++){const v=D.t[t].s[y];if(v==null)continue;o+='<circle cx="'+X(y)+'" cy="'+Y(v)+'" r="4" fill="'+(dash?'#FFFDF8':c)+'" stroke="'+c+'" stroke-width="2"/><circle cx="'+X(y)+'" cy="'+Y(v)+'" r="13" fill="transparent" data-tip="'+D.t[t].n+' '+y+': '+(v<0?'−':'+')+Math.abs(v)+' points a Test"/>'}
  o+='<text class="lab" x="'+(X(2026)+12)+'" y="'+(ly+6)+'">'+D.t[t].s3+'</text>'}
 return o+'</svg>'}
function draw(){const a=A.value,b=B.value;for(const [s,o] of [[A,b],[B,a]])for(const x of s.options)x.disabled=x.value===o;
 let na=0,nb=0,r='';for(const m of D.m){const va=m.v[a],vb=m.v[b],w=!m.b||va===vb?0:(va-vb)*m.b>0?1:-1;if(w>0)na++;if(w<0)nb++;
  r+='<div class="r"><div class="v'+(w>0?' on':'')+'" style="--t:'+D.t[a].c+'">'+(w>0?'<span aria-label="better">✓</span>':'')+m.x[a]+'</div><div class="l">'+m.l+'<small>'+m.n+'</small></div><div class="v'+(w<0?' on':'')+'" style="--t:'+D.t[b].c+'">'+m.x[b]+(w<0?'<span aria-label="better">✓</span>':'')+'</div></div>'}
 const n=na+nb,e=D.m.filter(m=>m.b).length-n;$('verdict').textContent=na===nb?D.t[a].n+' and '+D.t[b].n+' lead on '+na+' each':(na>nb?D.t[a].n:D.t[b].n)+' lead on '+Math.max(na,nb)+' of '+(n+e)+' measures';
 $('ha').innerHTML=fl(a)+D.t[a].n;$('hb').innerHTML=fl(b)+D.t[b].n;$('rows').innerHTML=r;$('chart').innerHTML=chart(a,b);
 const g=D.t[a].h[b];$('meet').innerHTML='<div class="nm">'+fl(a)+D.t[a].n+'</div><div class="sq" style="--t:'+D.t[a].c+'">'+g.g.map(x=>{const k=x[1]>x[2]?'w':x[1]<x[2]?'l':'d';return '<i class="'+k+'" tabindex="0" data-tip="'+x[0]+': '+D.t[a].n+' '+x[1]+'–'+x[2]+' '+D.t[b].n+'">'+k.toUpperCase()+'</i>'}).join('')+'</div><div class="n">'+g.w+'<small>expected '+g.e+'</small></div>';
 $('go').innerHTML=[a,b].map(t=>'<a class="btn" href="/deep-dive/'+t+'"><span>'+D.t[t].n+' deep dive</span><span aria-hidden="true">→</span></a>').join('')}
function pick(){history.replaceState(null,'','?a='+A.value+'&b='+B.value);draw()}
A.onchange=B.onchange=pick;$('swap').onclick=()=>{const x=A.value;A.value=B.value;B.value=x;pick()};draw();
// the table: sort by any measure
let cur='win',dir=1;function table(){const m=D.m.find(x=>x.k===$('by').value),s=N.slice().sort((x,y)=>(m.v[y]-m.v[x])*(m.b<0?-1:1)),mx=Math.max(...N.map(t=>Math.abs(m.v[t])));
 $('rank').innerHTML=s.map(t=>'<div><div class="nm">'+fl(t)+D.t[t].n+'</div><u>'+(m.v[t]<0||N.some(z=>m.v[z]<0)||m.k==='rank'||m.k==='age'?'':'<i style="width:'+(100*m.v[t]/mx).toFixed(1)+'%;background:'+D.t[t].c+'"></i>')+'</u><b>'+m.x[t]+'</b></div>').join('');$('bynote').textContent=m.n.charAt(0).toUpperCase()+m.n.slice(1)+(m.b<0?'. Lowest first.':'. Highest first.')}
D.m.forEach(m=>$('by').add(new Option(m.l,m.k)));$('by').onchange=table;table();
"""
COMPARE_CSS = """
.pick{display:grid;grid-template-columns:1fr auto 1fr;gap:10px;align-items:end;margin-top:18px}.pick label{font:600 14px Poppins,sans-serif;color:var(--ink2);display:grid;gap:5px;min-width:0}select{font:600 17px Poppins,sans-serif;width:100%;padding:12px;border-radius:12px;border:1px solid var(--line);background:var(--card);color:var(--ink);min-height:50px}
#swap{font:600 20px Poppins,sans-serif;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:12px;width:50px;height:50px;cursor:pointer}
#verdict{font:700 21px/1.3 Poppins,sans-serif;margin:20px 0 0;color:var(--ink)}.r,.hd{display:grid;grid-template-columns:1fr 1.7fr 1fr;align-items:center;gap:8px}.hd{padding-bottom:12px}.hd .nm:last-child{justify-content:flex-end}.r{padding:10px 0;border-top:1px solid var(--line)}
.r .v{font:600 19px/1.2 Poppins,sans-serif;font-variant-numeric:tabular-nums;color:var(--ink2)}.r .v:last-child{text-align:right}.r .v.on{font-weight:800;color:var(--ink)}.r .v span{display:inline-grid;place-items:center;width:20px;height:20px;border-radius:50%;background:var(--t);color:#fff;font:700 12px/1 Figtree,sans-serif;margin:0 8px 0 0;vertical-align:3px}.r .v:last-child span{margin:0 0 0 8px}
.r .l{text-align:center;font:600 15px/1.3 Poppins,sans-serif}.r .l small{display:block;font:400 14px/1.35 Figtree,sans-serif;color:var(--ink2)}.lab{font:700 17px Poppins,sans-serif;fill:var(--ink)}
#rank{display:grid;gap:12px}#rank>div{display:grid;grid-template-columns:150px 1fr 64px;gap:12px;align-items:center}#rank u{display:block;height:14px;text-decoration:none}#rank u i{display:block;height:100%;border-radius:0 4px 4px 0}#rank b{font:700 16px Poppins,sans-serif;text-align:right;font-variant-numeric:tabular-nums}
@media(max-width:600px){.r .v{font-size:16px;white-space:nowrap}.r .v span{width:18px;height:18px;margin-right:5px}.r .v:last-child span{margin-left:5px}#rank .nm{font-size:14px;gap:7px}.r .l{font-size:14px}.lab{font-size:27px}.r,.hd{grid-template-columns:1fr 1.9fr 1fr}.hd .nm{font-size:14px;flex-direction:column;align-items:flex-start;gap:5px}.hd .nm:last-child{align-items:flex-end;text-align:right}#rank>div{grid-template-columns:126px 1fr 50px;gap:8px}select{font-size:16px;padding:12px 8px}}
"""


def compare_page(D, W):
    S = D['teams']; k = D['kick']
    data = dict(m=measures(D), t={slug(t): dict(n=t, s3={'South Africa': 'S Africa', 'New Zealand': 'NZ'}.get(t, t), c=LOOK[t][4], s=S[t]['strength'], h={slug(o): dict(w=of(g, ' of '), e=g['e'], g=[[day(x[0]), x[1], x[2]] for x in g['games']]) for o, g in S[t]['h2h'].items()}) for t in N9})
    fav = sorted(N9, key=lambda t: -S[t]['sim']['win'])[:4]; w = {t: S[t]['sim']['win'] for t in fav}
    assert max(w.values()) < 25 and min(w.values()) > 15  # the headline below
    h1 = 'Four sides could win the 2027 World Cup. <em>None has better than a one-in-four chance.</em>'
    lede = 'Our model gives ' + ', '.join(f'{t} {w[t]:.0f}%' for t in fav[:3]) + f' and {fav[3]} {w[fav[3]]:.0f}%. So whichever side you pick, somebody else probably wins. Here are the top nine on the same measures. Compare any two.'
    return ''.join([head('Compare rugby’s top nine before the 2027 World Cup | RugbyAnalysis', plain(lede), '/deep-dive/', 'compare').replace('</style>', COMPARE_CSS + '</style>'),
        '<body style="--hb:#10213A;--ht:#F4EFE4;--hh:#C9A24B;--stripe:#C9A24B">', bar(False),
        f'<div class="hero"><div class="st"></div><div class="in"><div class="who">The road to 2027: nine deep dives</div><h1>{h1}</h1><p>{lede}</p></div></div><main>',
        '<h2>Compare two sides</h2><div class="pick"><label>First side<select id="a"></select></label><button id="swap" aria-label="Swap the two sides">⇄</button><label>Second side<select id="b"></select></label></div>',
        '<p id="verdict" aria-live="polite"></p><div class="panel"><div class="hd"><div class="nm" id="ha"></div><div></div><div class="nm" id="hb"></div></div><div id="rows"></div></div>',
        '<h2>Against each other since July 2022</h2><div class="panel h2h"><div id="meet"></div></div>',
        '<h2>Ten years, side by side</h2><p>Points a Test better or worse than an average leading side, after allowing for the opponent and the venue. Zero is an average leading side. The second side is dashed.</p><div class="panel" id="chart"></div><div id="go"></div>',
        '<h2>Rank all nine</h2><div class="pick" style="grid-template-columns:1fr"><label>Measure<select id="by"></select></label></div><p id="bynote" style="margin-top:10px"></p><div class="panel" id="rank"></div>',
        f'<h2>The side that kicks more <em>wins {pc(k["more"]["w"], k["more"]["n"])} of the time</em></h2><p>That is {of(k["more"], " of ")} Tests between these sides since July 2022 where we hold the kicking counts. Teams in front do kick more, so some of this is effect, not cause. But it holds for the underdog too: kicking more, they won {of(k["under_more"], " of ")}; kicking less, {of(k["under_less"], " of ")}.</p>',
        f'<h2>Read each deep dive</h2>{nations(W)}{NOTES}<footer>Published 31 December 2026. RugbyAnalysis is independent and not connected to any union. <a href="/privacy">Privacy</a></footer></main>',
        '<script>' + COMPARE_JS.replace('__D__', json.dumps(data, ensure_ascii=False, separators=(',', ':'))) + '</script>', TIP, '</body></html>'])


def main():
    D = ds.stats(); W = words(D)
    os.makedirs(os.path.join(OUT, 'img'), exist_ok=True)
    for t in N9:
        with open(os.path.join(HERE, 'flags', slug(t) + '.png'), 'rb') as a, open(os.path.join(OUT, 'img', f'flag-{slug(t)}.png'), 'wb') as b:
            b.write(a.read())
        open(os.path.join(OUT, slug(t) + '.html'), 'w', encoding='utf-8').write(nation_page(D, W, t))
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(compare_page(D, W))
    return D, W


if __name__ == '__main__':
    D, W = main()
    for t in N9: print(t, '|', plain(W[t]['h1']))
