"""Referees: one spelling per person, and their country for the flag beside their name.

The results files hold the referee as the source wrote them: 'Jess Ling', 'Jessica Ling', 'Jess Ling, Australia',
'Sam Grove White (Scotland', 'Doriane DOMENJO'. `clean(raw)` turns any of those into ('Jess Ling', 'Australia').

A country comes from the record itself when the source gave one ('..., Australia'), otherwise from NATIONS below.
NATIONS only lists referees whose union is certain; anyone else simply gets no flag. Add to it as new referees appear.
"""
import re

# Other spellings in the results -> the spelling to show.
SPELLING = {
    'Jeremy Rozier': 'Jérémy Rozier', 'Damián Schneider': 'Damian Schneider', 'Tómas Bertazza': 'Tomás Bertazza',
    'Takehito Namikawa': 'Takehito Namekawa', 'Dual Trainini': 'Tual Trainini', 'Sam Grove White': 'Sam Grove-White',
    'Inaki Munoz Martin': 'Inaki Munoz', 'Gonzalo de Achaval': 'Gonzalo De Achaval', 'Filipo Russo': 'Filippo Russo',
    'Jessica Ling': 'Jess Ling', 'Zoe Naude': 'Zoë Naudé', 'Bimeta Sene': 'Bineta Sene', 'Christabelle Lim Mee': 'Christabelle Lim',
    'Melissa Leboeuf': 'Mélissa Leboeuf', 'Adele Robert': 'Adèle Robert', 'Robert Adele': 'Adèle Robert', 'Marie Latos': 'Maria Latos',
    'Amber McLaughlan': 'Amber McLachlan', 'Gauthier Marion': 'Marion Gauthier', 'Elena Loredana Juncanariu': 'Loredana Juncanariu',
    'Loredena Juncanariu': 'Loredana Juncanariu', 'Stephane Rakotonirainy': 'Stéphane Rakotonirainy',
}

# Referee -> the union they referee for (nation names as in the results files).
NATIONS = {
    # Men's Tests
    "Ben O'Keeffe": 'New Zealand', 'Paul Williams': 'New Zealand', 'James Doleman': 'New Zealand', 'Angus Mabey': 'New Zealand',
    'Brendon Pickerill': 'New Zealand',
    'Angus Gardner': 'Australia', 'Nic Berry': 'Australia', 'Jordan Way': 'Australia', 'Damon Murphy': 'Australia',
    'Graham Cooper': 'Australia',
    'Luke Pearce': 'England', 'Matthew Carley': 'England', 'Karl Dickson': 'England', 'Christophe Ridley': 'England',
    'Wayne Barnes': 'England', 'Adam Leal': 'England', 'Anthony Woodthorpe': 'England',
    'Andrew Brace': 'Ireland', 'Eoghan Cross': 'Ireland', 'Chris Busby': 'Ireland', 'Frank Murphy': 'Ireland',
    'Mike Adamson': 'Scotland', 'Sam Grove-White': 'Scotland', 'Ben Blain': 'Scotland',
    'Craig Evans': 'Wales', 'Ben Breakspear': 'Wales',
    'Mathieu Raynal': 'France', 'Pierre Brousset': 'France', 'Luc Ramos': 'France', 'Ludovic Cayre': 'France',
    'Jérémy Rozier': 'France', 'Tual Trainini': 'France', 'Benoit Rousselet': 'France', 'Romain Poite': 'France',
    'Thomas Charabas': 'France',
    'Andrea Piardi': 'Italy', 'Gianluca Gnecchi': 'Italy', 'Federico Vedovelli': 'Italy',
    'Nika Amashukeli': 'Georgia', 'Shota Tevzadze': 'Georgia', 'Saba Abulashvili': 'Georgia',
    'Jaco Peyper': 'South Africa', 'Morné Ferreira': 'South Africa',
    'Damian Schneider': 'Argentina',
    'Katsuki Furuse': 'Japan', 'Takehito Namekawa': 'Japan', 'Tasuku Kawahara': 'Japan',
    'Paulo Duarte': 'Portugal',
    'Talent Gandiwa': 'Zimbabwe',
    # Women's Tests
    'Aimee Barrett-Theron': 'South Africa', 'Zoë Naudé': 'South Africa', 'Giana Viljoen': 'South Africa',
    'Aurélie Groizeleau': 'France', 'Doriane Domenjo': 'France', 'Bérénice Loubet': 'France',
    'Maggie Cogger-Orr': 'New Zealand', 'Natarsha Ganley': 'New Zealand',
    'Sara Cox': 'England', 'Holly Wood': 'England',
    'Clara Munarini': 'Italy',
    'Hollie Davidson': 'Scotland',
    'Joy Neville': 'Ireland',
    'Ella Goldsmith': 'Australia', 'Amber McLachlan': 'Australia', 'Jess Ling': 'Australia',
    'Kat Roche': 'United States',
    'Julianne Zussman': 'Canada', 'Emma Gallagher': 'Canada',
    'Precious Pazani': 'Zimbabwe',
    'Amber Stamp-Dunstan': 'Wales',
    'Hibiki Ikeda': 'Japan',
    'Sunny Lee': 'Hong Kong',
}

_COUNTRY_WORDS = {'Hong Kong China': 'Hong Kong', 'USA': 'United States'}


def _tidy(s):
    s = re.sub(r'<[^>]*>.*$', '', s)                     # 'Karl Dickson <br /><small> )</small>'
    s = re.sub(r'\s+', ' ', s).strip(' ,;()')
    # 'Doriane DOMENJO' -> 'Doriane Domenjo' (all-capital surnames only; keeps 'AJ', 'JP')
    return ' '.join(w.capitalize() if len(w) > 2 and w.isupper() else w for w in s.split(' '))


def clean(raw, countries=()):
    """('display name', 'country' or '') for a referee as written in the results. [countries] is the set of
    nation names, used to spot a country written after the name without a comma ('Ella Goldsmith Australia')."""
    if not isinstance(raw, str) or not raw.strip() or raw.strip().lower() == 'nan':
        return '', ''
    s = _tidy(raw)
    country = ''
    m = re.match(r'^(.*?)\s*[,(]\s*([^,()]+?)\s*\)?$', s)         # 'Name, Country' or 'Name (Country'
    if m and m.group(1):
        s, country = m.group(1).strip(), m.group(2).strip()
    else:
        for c in sorted(countries, key=len, reverse=True):
            if s.endswith(' ' + c) and len(s) > len(c) + 3:
                s, country = s[:-len(c)].strip(), c
                break
    country = _COUNTRY_WORDS.get(country, country)
    s = SPELLING.get(s, s)
    return s, country or NATIONS.get(s, '')


def clean_all(raws, countries=()):
    """clean() for a whole column, then a country written once ('Jess Ling, Australia') is used for that
    referee's other games too. Returns (names, countries), two lists as long as [raws]."""
    pairs = [clean(x, countries) for x in raws]
    learned = {n: c for n, c in pairs if n and c}
    return [n for n, _ in pairs], [c or learned.get(n, '') for n, c in pairs]
