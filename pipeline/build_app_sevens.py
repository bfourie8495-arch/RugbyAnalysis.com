"""The app's sevens feed, site/app/sevens.json, from the same data as the website's sevens page (sevens_data.json
and sevens_calendar.json): the season's tournaments, the latest finals, the series standings, the series champions
and each nation's honours, for the men and the women.

Run by build_all.py after build_app_clubs.py.
"""
import collections, datetime as dt, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'site', 'app', 'sevens.json')
TODAY = dt.date.today().isoformat()
RESULTS = 16

# short code and ISO code (for the flag emoji) of every nation with a sevens final or a top-six finish
NATIONS = {'Argentina': ('ARG', 'ar'), 'Australia': ('AUS', 'au'), 'Canada': ('CAN', 'ca'), 'England': ('ENG', 'gb-eng'), 'Fiji': ('FIJ', 'fj'),
           'France': ('FRA', 'fr'), 'Great Britain': ('GBR', 'gb'), 'Ireland': ('IRE', 'ie'), 'Japan': ('JPN', 'jp'), 'Kenya': ('KEN', 'ke'),
           'Mexico': ('MEX', 'mx'), 'New Zealand': ('NZL', 'nz'), 'Russia': ('RUS', 'ru'), 'Samoa': ('SAM', 'ws'), 'Scotland': ('SCO', 'gb-sct'),
           'South Africa': ('RSA', 'za'), 'Spain': ('ESP', 'es'), 'Tonga': ('TGA', 'to'), 'United States': ('USA', 'us'), 'Uruguay': ('URU', 'uy'),
           'Brazil': ('BRA', 'br'), 'China': ('CHN', 'cn'), 'Wales': ('WAL', 'gb-wls')}


def side(D, g, playing):
    """One side's feed. [playing]: the last season in the standings isn't over, so its leader isn't a champion yet."""
    top = D['top'][g]
    done = top[:-1] if playing else top
    ev = sorted((e for e in D['events'] if e['g'] == g), key=lambda e: e['ym'])
    H = collections.defaultdict(lambda: [0, 0, 0, 0, 0])  # series titles, tournament wins, finals, Olympic golds, World Cups
    for s in done:
        H[s['codes'][0]][0] += 1
    for e in ev:
        H[e['ch']][1] += 1
        H[e['ch']][2] += 1
        if e['ru']: H[e['ru']][2] += 1
    med = sorted((m for m in D['med'] if m['g'] == g), key=lambda m: -m['y'])
    for m in med:
        H[m['ch']][3 if m['kind'] == 'oly' else 4] += 1
    honours = sorted(([t] + v for t, v in H.items() if v[0] or v[1] or v[3] or v[4]), key=lambda x: (-x[1], -x[2], -x[4], -x[3], x[0]))
    return {
        'since': top[0]['season'], 'season': top[-1]['season'], 'playing': playing, 'rounds': top[-1]['rds'], 'points': top[-1]['pts'],
        'table': [t for t in top[-1]['codes'] if t], 'events': len(ev),
        'results': [{'t': e['title'], 'host': e['host'], 'ym': e['ym'], 'ch': e['ch'], 'ru': e['ru'], 's1': e['s1'], 's2': e['s2']} for e in ev[-RESULTS:][::-1]],
        'champions': [{'s': s['season'], 'top': [t for t in s['codes'][:3] if t], 'pts': s['pts']} for s in done[::-1]],
        'honours': honours,
        'finals': [{'k': m['kind'], 'y': m['y'], 'ch': m['ch'], 'ru': m['ru'], 's': m['s'], 'host': m['host']} for m in med]}


def main():
    D = json.load(open(os.path.join(HERE, 'sevens_data.json'), encoding='utf-8'))
    cal = json.load(open(os.path.join(HERE, 'sevens_calendar.json'), encoding='utf-8'))['events']
    playing = any(e['end'] >= TODAY for e in cal)
    out = {'asOf': TODAY, 'calendar': [{'n': e['name'], 's': e['start'], 'e': e['end'], 'v': e['venue']} for e in cal],
           'm': side(D, 'm', playing), 'w': side(D, 'w', playing)}
    names = {t for g in 'mw' for s in [out[g]] for t in s['table'] + [h[0] for h in s['honours']] + [t for c in s['champions'] for t in c['top']]
             + [x for r in s['results'] + s['finals'] for x in (r['ch'], r['ru']) if x]}
    out['nations'] = {t: dict(zip(('code', 'iso'), NATIONS.get(t, (t[:3].upper(), ''))), p=D['cols'].get(t, ['#14243D'])[0], onp=D['cols'].get(t, ['', '#FFFFFF'])[1])
                      for t in sorted(names)}
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('sevens.json: %d nations, %d KB' % (len(names), os.path.getsize(OUT) // 1024))


if __name__ == '__main__':
    main()
