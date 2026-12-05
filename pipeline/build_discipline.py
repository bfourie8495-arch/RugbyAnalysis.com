"""The disciplinary table: site/discipline.html (served at rugbyanalysis.com/discipline).

Every ban in senior men's Tests since July 2023, from pipeline/discipline_cases.csv, measured against the going
rate (the average ban) for the same offence, for the whole record and for July 2023 onwards. Add new hearings to the CSV (one row each, `outcome` banned or
cleared, `weeks` blank when cleared) and run this script; the page and its numbers follow.
"""
import csv, html, json, os, random, statistics as st
from collections import defaultdict
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'discipline_cases.csv')
OUT = os.path.join(HERE, '..', 'site', 'discipline.html')
RECENT = '2023-07-01'  # the December 2026 posts covered July 2023 on; the page offers that view too

SIX = {'England', 'France', 'Ireland', 'Italy', 'Scotland', 'Wales'}
SANZ = {'South Africa', 'New Zealand', 'Australia', 'Argentina'}
ISO = {'South Africa': 'za', 'New Zealand': 'nz', 'Australia': 'au', 'Argentina': 'ar', 'England': 'gb-eng', 'France': 'fr',
       'Ireland': 'ie', 'Italy': 'it', 'Scotland': 'gb-sct', 'Wales': 'gb-wls', 'Fiji': 'fj', 'Samoa': 'ws', 'Tonga': 'to',
       'Japan': 'jp', 'Romania': 'ro', 'Portugal': 'pt', 'Namibia': 'na', 'Belgium': 'be', 'Georgia': 'ge', 'Chile': 'cl',
       'Uruguay': 'uy', 'USA': 'us', 'Brazil': 'br'}


def flag(country):
    c = ISO.get(country, '')
    if not c:
        return ''
    if c.startswith('gb-'):  # England, Scotland, Wales: tag sequences
        return '\U0001F3F4' + ''.join(chr(0xE0000 + ord(x)) for x in 'gb' + c[3:]) + '\U000E007F'
    return ''.join(chr(0x1F1E6 + ord(x) - 97) for x in c)


def bloc(c):
    return 'sanz' if c in SANZ else 'six' if c in SIX else 'rest'


def kind(offence):
    return 'tackle' if offence.startswith('Dangerous') else 'ruck' if offence.startswith('Ruck') else 'foul'


def load():
    rows = list(csv.DictReader(open(SRC, encoding='utf-8')))
    for r in rows:
        r['weeks'] = float(r['weeks']) if r['weeks'] else None
    return rows


def stats(rows):
    banned = [r for r in rows if r['outcome'] == 'banned']
    by_off = defaultdict(list)
    for r in banned:
        by_off[r['offence']].append(r['weeks'])
    rate = {o: st.mean(w) for o, w in by_off.items()}
    for r in banned:
        r['index'] = r['weeks'] / rate[r['offence']]

    def mean_index(pred):
        x = [r['index'] for r in banned if pred(r)]
        return (st.mean(x), len(x)) if x else (None, 0)

    countries = defaultdict(list)
    for r in banned:
        countries[r['country']].append(r)
    table = []
    for c, rs in countries.items():
        k = defaultdict(int)
        for r in rs:
            k[kind(r['offence'])] += 1
        table.append({'country': c, 'flag': flag(c), 'bloc': bloc(c), 'bans': len(rs), 'tackle': k['tackle'], 'ruck': k['ruck'],
                      'foul': k['foul'], 'weeks': sum(r['weeks'] for r in rs), 'avg': st.mean(r['weeks'] for r in rs),
                      'index': st.mean(r['index'] for r in rs)})
    table.sort(key=lambda t: (-t['bans'], -t['weeks']))

    # How often a gap this big between the two groups turns up by chance (shuffle who is who, 20,000 times).
    s = [r['index'] for r in banned if bloc(r['country']) == 'sanz']
    n = [r['index'] for r in banned if bloc(r['country']) == 'six']
    obs, pool, rnd, hits = st.mean(s) - st.mean(n), s + n, random.Random(7), 0
    for _ in range(20000):
        rnd.shuffle(pool)
        hits += abs(st.mean(pool[:len(s)]) - st.mean(pool[len(s):])) >= abs(obs)
    groups = ('sanz', 'six', 'rest')
    return {
        'rate': rate, 'counts': {o: len(w) for o, w in by_off.items()}, 'table': table,
        'sanz': mean_index(lambda r: bloc(r['country']) == 'sanz'), 'six': mean_index(lambda r: bloc(r['country']) == 'six'),
        'rest': mean_index(lambda r: bloc(r['country']) == 'rest'),
        'sa': mean_index(lambda r: r['country'] == 'South Africa'),
        'other3': mean_index(lambda r: r['country'] in SANZ - {'South Africa'}),
        'chance': hits / 20000,
        'bodies': {b: {g: mean_index(lambda r, b=b, g=g: r['body'] == b and bloc(r['country']) == g) for g in groups}
                   for b in ('Six Nations', 'World Rugby', 'SANZAAR')},
        'eras': {e: {g: mean_index(lambda r, e=e, g=g: (r['date'] < RECENT) == (e == 'before') and bloc(r['country']) == g)
                     for g in groups} for e in ('before', 'since')},
    }


def x(v):
    return f'{v:.2f}×' if v is not None else '–'


def cell(v):
    return f'{x(v[0])} <small>({v[1]})</small>' if v[1] else '<span class="z">–</span>'


def month(d):
    return date.fromisoformat(d).strftime('%B %Y')


def block(rows, s, key):
    """One period's numbers: headline, (for the full record) then v now, the going rate, who judged, the caveats."""
    esc = html.escape
    first, last = min(r['date'] for r in rows), max(r['date'] for r in rows)
    ratio = s['sanz'][0] / s['six'][0]
    one_team = s['sa'][0] - s['other3'][0] > 0.1
    rate_rows = ''.join(f'<tr><td>{esc(o)}</td><td>{s["counts"][o]}</td><td><b>{w:.1f}</b></td></tr>'
                        for o, w in sorted(s['rate'].items(), key=lambda kv: -s['counts'][kv[0]]))
    body_rows = ''.join(f'<tr><td>{b}</td><td>{cell(g["sanz"])}</td><td>{cell(g["six"])}</td><td class="hide-s">{cell(g["rest"])}</td></tr>'
                        for b, g in s['bodies'].items())
    sides = (f"{s['sanz'][1]} bans on each side" if s['sanz'][1] == s['six'][1] else f"{s['sanz'][1]} and {s['six'][1]} bans")
    era = ''
    if key == 'all':
        e = s['eras']
        era = f"""<div class="k">Then and now</div>
<h2>The gap is <em>recent</em></h2>
<p>The same going rate, split at July 2023. Before then the two groups were close; since, Six Nations players’ bans have come in well under the going rate while the south’s big four stayed about level with it.</p>
<div class="tw"><table><thead><tr><th>Period</th><th>🇿🇦 🇳🇿 🇦🇺 🇦🇷</th><th>Six Nations</th><th class="hide-s">Everyone else</th></tr></thead><tbody>
<tr><td>Sept 2019 – June 2023</td><td>{cell(e['before']['sanz'])}</td><td>{cell(e['before']['six'])}</td><td class="hide-s">{cell(e['before']['rest'])}</td></tr>
<tr><td>July 2023 – now</td><td>{cell(e['since']['sanz'])}</td><td>{cell(e['since']['six'])}</td><td class="hide-s">{cell(e['since']['rest'])}</td></tr></tbody></table></div>"""
    return f"""<section data-p="{key}"{'' if key == 'all' else ' hidden'}>
<h1>The south’s big four get <em>{round((ratio - 1) * 100)}% longer bans</em>.{' Mostly one team.' if one_team else ''}</h1>
<p><b>{len(rows)} disciplinary hearings</b> from men’s Tests, {month(first)} to {month(last)}, every ban measured against the <b>going rate</b>: the average ban for the same offence in this period. 1.00× is exactly the going rate.</p>
<div class="boxes">
<div class="box g"><div class="l">🇿🇦 🇳🇿 🇦🇺 🇦🇷</div><div class="v">{x(s['sanz'][0])}</div><div class="t">the going rate · {s['sanz'][1]} bans</div></div>
<div class="box"><div class="l">Six Nations sides</div><div class="v">{x(s['six'][0])}</div><div class="t">the going rate · {s['six'][1]} bans</div></div></div>
<p>Everyone else: <b>{x(s['rest'][0])}</b> ({s['rest'][1]} bans). The Springboks alone are at <b>{x(s['sa'][0])}</b> ({s['sa'][1]} bans); New Zealand, Australia and Argentina together at <b>{x(s['other3'][0])}</b>.</p>
{era}
<div class="k">The going rate</div>
<h2>Average ban for each offence</h2>
<div class="tw"><table><thead><tr><th>Offence</th><th>Bans</th><th>Avg weeks</th></tr></thead><tbody>{rate_rows}</tbody></table></div>
<div class="k">Who ran the hearing</div>
<h2>Against the going rate, by who judged</h2>
<p>Six Nations Rugby runs the Six Nations and the northern autumn Tests; World Rugby the World Cup and most other July and November Tests; SANZAAR the Rugby Championship and southern Tests. Bans in brackets: small numbers swing a lot.</p>
<div class="tw"><table><thead><tr><th>Run by</th><th>🇿🇦 🇳🇿 🇦🇺 🇦🇷</th><th>Six Nations</th><th class="hide-s">Everyone else</th></tr></thead><tbody>{body_rows}</tbody></table></div>
<div class="k">Before you light the braai</div>
<div class="pts">
<div class="g"><b>{'It’s the Springboks, not the whole south.' if one_team else 'It’s the south together.'}</b> South Africa sit at {x(s['sa'][0])}; New Zealand, Australia and Argentina together at {x(s['other3'][0])}.</div>
<div><b>Records count.</b> Panels knock less off for players with previous bans, and some players are in this list more than once.</div>
<div><b>Small numbers.</b> With {sides}, a gap this big between the two groups turns up by chance about 1 time in {round(1 / s['chance'])}. Suspicious, not proven.</div>
</div></section>"""


def page(periods):
    rows = periods['all'][0]
    s_all = periods['all'][1]
    ratio = s_all['sanz'][0] / s_all['six'][0]
    tables = {k: [{kk: (round(v, 3) if isinstance(v, float) else v) for kk, v in t.items()} for t in s['table']]
              for k, (_, s, _) in periods.items()}
    since = {k: min(r['date'] for r in rs) for k, (rs, _, _) in periods.items()}
    cases = [{'d': r['date'], 'p': r['player'], 'c': r['country'], 'f': flag(r['country']), 'comp': r['competition'],
              'body': r['body'], 'o': r['offence'], 'law': r['law'], 'w': r['weeks'], 'out': r['outcome'], 'src': r['source']}
             for r in sorted(rows, key=lambda r: r['date'], reverse=True)]
    blocks = '\n'.join(block(rs, s, k) for k, (rs, s, _) in periods.items())
    switch = ''.join(f'<button data-p="{k}" aria-pressed="{str(k == "all").lower()}">{label}</button>' for k, (_, _, label) in periods.items())
    return f"""<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rugby's disciplinary table: who gets the longest bans?</title>
<meta name="description" content="Every ban in men's Test rugby since {month(min(r['date'] for r in rows))}, by country and offence, measured against the going rate. Do southern hemisphere sides get longer bans?">
<meta property="og:title" content="Rugby's disciplinary table"><meta property="og:description" content="Since {month(min(r['date'] for r in rows))}, South Africa, New Zealand, Australia and Argentina get bans {round((ratio - 1) * 100)}% longer than Six Nations players for the same offence.">
<meta property="og:image" content="https://rugbyanalysis.com/logo/icon-512.png">
<link rel="icon" type="image/png" sizes="180x180" href="/logo/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400..700&family=Poppins:wght@600;700;800&display=swap" rel="stylesheet">
<style>
:root{{--navy:#10213A;--gold:#C9A24B;--gold-ink:#85601B;--cream:#F4EFE4;--ink:#10213A;--ink2:#4A5568;--line:#E2DCCD;--card:#FFFDF8;--grey:#B9BDC7}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--cream);color:var(--ink);font:400 16px/1.5 Figtree,system-ui,sans-serif}}
main{{max-width:760px;margin:0 auto;padding:20px 16px 48px}}a{{color:inherit}}
.brand{{display:flex;align-items:center;gap:10px;text-decoration:none;font:700 20px/1 Poppins,sans-serif}}.brand img{{width:40px;height:40px;border-radius:10px}}
.k{{display:flex;align-items:center;gap:10px;margin:36px 0 8px;color:var(--gold-ink);font:700 12px/1 Poppins,sans-serif;letter-spacing:.16em;text-transform:uppercase}}.k:before{{content:"";width:22px;height:2px;background:var(--gold)}}
h1{{font:800 34px/1.12 Poppins,sans-serif;margin:22px 0 10px;letter-spacing:-.02em}}h1 em,h2 em{{font-style:normal;color:var(--gold-ink)}}
h2{{font:700 22px/1.25 Poppins,sans-serif;margin:0 0 8px}}p{{margin:0 0 10px;color:var(--ink2)}}p b{{color:var(--ink)}}
.boxes{{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:14px 0}}
.box{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px}}.box.g{{border:2px solid var(--gold)}}
.box .l{{font:700 11px/1.2 Poppins,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--ink2)}}
.box .v{{font:800 36px/1.1 Poppins,sans-serif;margin-top:6px;font-variant-numeric:tabular-nums}}.box.g .v{{color:var(--gold-ink)}}.box .t{{font-size:14px;color:var(--ink2)}}
.tw{{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:14px;margin-top:10px}}
table{{width:100%;border-collapse:collapse;font-size:15px;font-variant-numeric:tabular-nums}}
th{{font:700 11px/1.2 Poppins,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:var(--ink2);text-align:right;padding:12px 10px 8px;white-space:nowrap}}
th button{{all:unset;cursor:pointer}}th button:focus-visible{{outline:2px solid var(--gold);outline-offset:2px}}th[aria-sort] button:after{{content:" ↓";color:var(--gold-ink)}}th[aria-sort=ascending] button:after{{content:" ↑"}}
td{{padding:8px 10px;text-align:right;border-top:1px solid var(--line);white-space:nowrap}}th:first-child,td:first-child{{text-align:left}}td:first-child{{font:600 15px Poppins,sans-serif;white-space:normal}}
tr.sa td{{color:var(--gold-ink)}}td .z{{color:#C9C2B2}}
.ix{{display:inline-block;width:110px;height:10px;position:relative;vertical-align:middle;margin-left:8px}}.ix:before{{content:"";position:absolute;left:50%;top:-3px;bottom:-3px;width:2px;background:var(--navy)}}.ix i{{position:absolute;top:0;height:10px;border-radius:3px}}
.pts div{{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--grey);border-radius:12px;padding:12px 14px;margin-top:8px;color:var(--ink2)}}.pts div.g{{border-left-color:var(--gold)}}.pts b{{color:var(--ink)}}
.filters{{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}}select,input{{font:inherit;padding:9px 12px;border-radius:10px;border:1px solid var(--line);background:var(--card);color:var(--ink);min-height:44px}}input{{flex:1;min-width:160px}}
.case td{{white-space:normal;vertical-align:top;text-align:left}}.case th{{text-align:left}}.case td:last-child,.case th:last-child{{text-align:right}}.case td:first-child{{white-space:nowrap}}.case small{{display:block;color:var(--ink2);font:400 13px/1.35 Figtree,sans-serif}}
.btn{{display:flex;align-items:center;justify-content:space-between;gap:12px;text-decoration:none;border-radius:14px;padding:14px 16px;margin-top:10px;font:600 16px/1.3 Poppins,sans-serif;background:var(--navy);color:var(--cream)}}.btn small{{display:block;font:400 14px/1.4 Figtree,sans-serif;color:#C8D0DE}}
footer{{margin-top:32px;font-size:13px;color:var(--ink2)}}
@media(max-width:560px){{h1{{font-size:28px}}.box .v{{font-size:30px}}.ix{{width:44px;margin-left:5px}}.hide-s,.case small.hide-s{{display:none}}th,td{{padding-left:7px;padding-right:7px}}}}
.seg{{display:inline-flex;margin-top:18px;border:1px solid var(--line);border-radius:999px;overflow:hidden;background:var(--card)}}
.seg button{{font:600 14px Poppins,sans-serif;border:0;background:none;color:var(--ink2);padding:10px 16px;min-height:44px;cursor:pointer}}.seg button[aria-pressed=true]{{background:var(--navy);color:var(--cream)}}
td small{{color:var(--ink2);font:400 12px Figtree,sans-serif}}
</style></head><body><main>
<a class="brand" href="/"><img src="/logo/icon-180.png" alt="">RugbyAnalysis</a>
<div class="seg" role="group" aria-label="Period">{switch}</div>
<p style="font-size:14px;margin:8px 0 0">Here from our Instagram or Facebook post? It covered July 2023 onwards: tap <b>Since July 2023</b>.</p>
{blocks}
<div class="k">The table</div>
<h2>Bans by country</h2>
<p>Tap a heading to sort. <b>v going rate</b> compares each ban with the average for its offence, so a country that commits heavier offences isn’t penalised for it.</p>
<div class="tw"><table id="tbl"><thead><tr><th><button data-k="country">Country</button></th><th aria-sort="descending"><button data-k="bans">Bans</button></th><th class="hide-s"><button data-k="tackle">Tackle</button></th><th class="hide-s"><button data-k="ruck">Ruck</button></th><th class="hide-s"><button data-k="foul">Foul play</button></th><th class="hide-s"><button data-k="weeks">Weeks</button></th><th><button data-k="avg">Avg</button></th><th><button data-k="index">v going rate</button></th></tr></thead><tbody></tbody></table></div>
<p style="font-size:14px;margin-top:8px">Tackle: dangerous tackle or head contact. Ruck: ruck and clear-out. Foul play: strikes, headbutts, stamps, eye contact, tip tackles and misconduct. Weeks: total banned. Countries with one or two bans are less reliable.</p>

<div class="k">Every hearing</div>
<h2 id="ch">All cases</h2>
<div class="filters"><select id="fc" aria-label="Country"><option value="">All countries</option></select><input id="fq" type="search" placeholder="Search a player or competition" aria-label="Search"></div>
<div class="tw"><table class="case"><thead><tr><th>Date</th><th>Player and offence</th><th>Ban</th></tr></thead><tbody id="cases"></tbody></table></div>

<a class="btn" href="https://www.instagram.com/rugby_analysis_stats/"><span>More like this on Instagram<small>@rugby_analysis_stats</small></span><span aria-hidden="true">&rarr;</span></a>
<footer>Players only, senior men’s Test matches (coaches, A sides, uncapped XVs and Lions games left out; red cards “sufficient” after two yellows aren’t hearings). Bans as published by World Rugby, Six Nations Rugby and SANZAAR, plus hearing reports in the press where their lists don’t reach (Six Nations before 2024, SANZAAR and World Cup warm-ups). World Rugby’s own list starts at the 2019 World Cup, so that’s where this starts; some 2019–2023 cases may be missing. Some bans can be cut by a week through a tackle-technique course, which the bodies record differently. Cleared cases are listed but left out of the averages. <a href="/">RugbyAnalysis.com</a> · <a href="/privacy">Privacy</a></footer>
</main>
<script>
const T={json.dumps(tables, ensure_ascii=False)};
const S={json.dumps(since)};
const C={json.dumps(cases, ensure_ascii=False)};
let P=location.hash=='#since-2023'?'recent':'all',key='bans',dir=-1;
function bar(v){{const lo=.5,hi=1.5,p=x=>(Math.min(Math.max(x,lo),hi)-lo)/(hi-lo)*100,a=Math.min(p(1),p(v)),b=Math.max(p(1),p(v));
return `<span class="ix" aria-hidden="true"><i style="left:${{a}}%;width:${{Math.max(b-a,1)}}%;background:${{v>1?'#C9A24B':'#10213A'}}"></i></span>`}}
function drawT(){{const rows=[...T[P]].sort((a,b)=>(typeof a[key]=='string'?a[key].localeCompare(b[key]):a[key]-b[key])*dir||b.bans-a.bans);
document.querySelector('#tbl tbody').innerHTML=rows.map(t=>`<tr class="${{t.country=='South Africa'?'sa':''}}"><td>${{t.flag}} ${{t.country}}</td><td>${{t.bans}}</td><td class="hide-s">${{t.tackle||'<span class=z>–</span>'}}</td><td class="hide-s">${{t.ruck||'<span class=z>–</span>'}}</td><td class="hide-s">${{t.foul||'<span class=z>–</span>'}}</td><td class="hide-s">${{t.weeks}}</td><td>${{t.avg.toFixed(1)}}</td><td><b>${{t.index.toFixed(2)}}</b>${{bar(t.index)}}</td></tr>`).join('');
document.querySelectorAll('#tbl th').forEach(th=>{{const b=th.querySelector('button');if(b.dataset.k==key)th.setAttribute('aria-sort',dir<0?'descending':'ascending');else th.removeAttribute('aria-sort')}})}}
document.querySelectorAll('#tbl th button').forEach(b=>b.onclick=()=>{{dir=b.dataset.k==key?-dir:(b.dataset.k=='country'?1:-1);key=b.dataset.k;drawT()}});
const fc=document.getElementById('fc'),fq=document.getElementById('fq');
[...new Set(C.map(c=>c.c))].sort().forEach(c=>fc.add(new Option(c,c)));
function fmt(d){{return new Date(d+'T12:00:00').toLocaleDateString('en-GB',{{day:'numeric',month:'short',year:'numeric'}})}}
function drawC(){{const q=fq.value.toLowerCase(),list=C.filter(c=>c.d>=S[P]&&(!fc.value||c.c==fc.value)&&(!q||(c.p+' '+c.comp+' '+c.o).toLowerCase().includes(q)));
document.getElementById('ch').textContent=`All ${{C.filter(c=>c.d>=S[P]).length}} cases`;
document.getElementById('cases').innerHTML=list.map(c=>`<tr><td>${{fmt(c.d)}}</td><td>${{c.f}} ${{c.p}}<small>${{c.o}}${{c.law=='Misconduct'?'':' (law '+c.law+')'}} · ${{c.comp}}</small><small class="hide-s">Heard by ${{c.body}} · ${{c.src}}</small></td><td>${{c.out=='banned'?'<b>'+c.w+' wk'+(c.w==1?'':'s')+'</b>':'Cleared'}}</td></tr>`).join('')||'<tr><td colspan=3>No cases match.</td></tr>'}}
function setP(p){{P=p;document.querySelectorAll('section[data-p]').forEach(s=>s.hidden=s.dataset.p!=p);document.querySelectorAll('.seg button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.p==p));drawT();drawC()}}
document.querySelectorAll('.seg button').forEach(b=>b.onclick=()=>{{setP(b.dataset.p);history.replaceState(null,'',b.dataset.p=='recent'?'#since-2023':location.pathname)}});
fc.onchange=drawC;fq.oninput=drawC;setP(P);
</script></body></html>
"""


if __name__ == '__main__':
    rows = load()
    recent = [r for r in rows if r['date'] >= RECENT]
    periods = {'all': (rows, stats(rows), f"Since {date.fromisoformat(min(r['date'] for r in rows)).year}"),
               'recent': (recent, stats(recent), 'Since July 2023')}
    open(OUT, 'w', encoding='utf-8').write(page(periods))
    for k, (rs, s, label) in periods.items():
        print(f"{label}: {len(rs)} hearings, south's big four {s['sanz'][0]:.2f}x v Six Nations {s['six'][0]:.2f}x, chance 1 in {round(1 / s['chance'])}")
