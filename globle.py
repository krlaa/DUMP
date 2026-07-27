#!/usr/bin/env python3
"""Globle CLI — an ASCII terminal clone of the Globle geography guessing game.

A secret mystery country is chosen at random. You guess country names one at a
time. After each guess the guessed country lights up on an ASCII world map,
heat-colored by how close it is to the target (red = hot/close, blue = cold/far).
Keep guessing until you find the exact country. Fewer guesses is better.

No dependencies — Python 3 standard library only.

Usage:
    python3 globle.py            # play (random country)
    python3 globle.py --no-color # disable ANSI colors
    python3 globle.py --seed 42  # reproducible target (for practice/sharing)
"""

import argparse
import difflib
import math
import os
import random
import sys
import unicodedata

# --------------------------------------------------------------------------- #
# Country data: (ISO code, latitude, longitude, name)
# Centroid coordinates from Google's public "countries" canonical dataset.
# --------------------------------------------------------------------------- #
_RAW = """
AD,42.546245,1.601554,Andorra
AE,23.424076,53.847818,United Arab Emirates
AF,33.93911,67.709953,Afghanistan
AG,17.060816,-61.796428,Antigua and Barbuda
AL,41.153332,20.168331,Albania
AM,40.069099,45.038189,Armenia
AO,-11.202692,17.873887,Angola
AR,-38.416097,-63.616672,Argentina
AT,47.516231,14.550072,Austria
AU,-25.274398,133.775136,Australia
AZ,40.143105,47.576927,Azerbaijan
BA,43.915886,17.679076,Bosnia and Herzegovina
BB,13.193887,-59.543198,Barbados
BD,23.684994,90.356331,Bangladesh
BE,50.503887,4.469936,Belgium
BF,12.238333,-1.561593,Burkina Faso
BG,42.733883,25.48583,Bulgaria
BH,25.930414,50.637772,Bahrain
BI,-3.373056,29.918886,Burundi
BJ,9.30769,2.315834,Benin
BN,4.535277,114.727669,Brunei
BO,-16.290154,-63.588653,Bolivia
BR,-14.235004,-51.92528,Brazil
BS,25.03428,-77.39628,Bahamas
BT,27.514162,90.433601,Bhutan
BW,-22.328474,24.684866,Botswana
BY,53.709807,27.953389,Belarus
BZ,17.189877,-88.49765,Belize
CA,56.130366,-106.346771,Canada
CD,-4.038333,21.758664,Democratic Republic of the Congo
CF,6.611111,20.939444,Central African Republic
CG,-0.228021,15.827659,Republic of the Congo
CH,46.818188,8.227512,Switzerland
CI,7.539989,-5.54708,Cote d'Ivoire
CL,-35.675147,-71.542969,Chile
CM,7.369722,12.354722,Cameroon
CN,35.86166,104.195397,China
CO,4.570868,-74.297333,Colombia
CR,9.748917,-83.753428,Costa Rica
CU,21.521757,-77.781167,Cuba
CV,16.002082,-24.013197,Cape Verde
CY,35.126413,33.429859,Cyprus
CZ,49.817492,15.472962,Czechia
DE,51.165691,10.451526,Germany
DJ,11.825138,42.590275,Djibouti
DK,56.26392,9.501785,Denmark
DM,15.414999,-61.370976,Dominica
DO,18.735693,-70.162651,Dominican Republic
DZ,28.033886,1.659626,Algeria
EC,-1.831239,-78.183406,Ecuador
EE,58.595272,25.013607,Estonia
EG,26.820553,30.802498,Egypt
ER,15.179384,39.782334,Eritrea
ES,40.463667,-3.74922,Spain
ET,9.145,40.489673,Ethiopia
FI,61.92411,25.748151,Finland
FJ,-16.578193,179.414413,Fiji
FM,7.425554,150.550812,Micronesia
FR,46.227638,2.213749,France
GA,-0.803689,11.609444,Gabon
GB,55.378051,-3.435973,United Kingdom
GD,12.262776,-61.604171,Grenada
GE,42.315407,43.356892,Georgia
GH,7.946527,-1.023194,Ghana
GM,13.443182,-15.310139,Gambia
GN,9.945587,-9.696645,Guinea
GQ,1.650801,10.267895,Equatorial Guinea
GR,39.074208,21.824312,Greece
GT,15.783471,-90.230759,Guatemala
GW,11.803749,-15.180413,Guinea-Bissau
GY,4.860416,-58.93018,Guyana
HN,15.199999,-86.241905,Honduras
HR,45.1,15.2,Croatia
HT,18.971187,-72.285215,Haiti
HU,47.162494,19.503304,Hungary
ID,-0.789275,113.921327,Indonesia
IE,53.41291,-8.24389,Ireland
IL,31.046051,34.851612,Israel
IN,20.593684,78.96288,India
IQ,33.223191,43.679291,Iraq
IR,32.427908,53.688046,Iran
IS,64.963051,-19.020835,Iceland
IT,41.87194,12.56738,Italy
JM,18.109581,-77.297508,Jamaica
JO,30.585164,36.238414,Jordan
JP,36.204824,138.252924,Japan
KE,-0.023559,37.906193,Kenya
KG,41.20438,74.766098,Kyrgyzstan
KH,12.565679,104.990963,Cambodia
KI,-3.370417,-168.734039,Kiribati
KM,-11.875001,43.872219,Comoros
KN,17.357822,-62.782998,Saint Kitts and Nevis
KP,40.339852,127.510093,North Korea
KR,35.907757,127.766922,South Korea
KW,29.31166,47.481766,Kuwait
KZ,48.019573,66.923684,Kazakhstan
LA,19.85627,102.495496,Laos
LB,33.854721,35.862285,Lebanon
LC,13.909444,-60.978893,Saint Lucia
LI,47.166,9.555373,Liechtenstein
LK,7.873054,80.771797,Sri Lanka
LR,6.428055,-9.429499,Liberia
LS,-29.609988,28.233608,Lesotho
LT,55.169438,23.881275,Lithuania
LU,49.815273,6.129583,Luxembourg
LV,56.879635,24.603189,Latvia
LY,26.3351,17.228331,Libya
MA,31.791702,-7.09262,Morocco
MC,43.750298,7.412841,Monaco
MD,47.411631,28.369885,Moldova
ME,42.708678,19.37439,Montenegro
MG,-18.766947,46.869107,Madagascar
MH,7.131474,171.184478,Marshall Islands
MK,41.608635,21.745275,North Macedonia
ML,17.570692,-3.996166,Mali
MM,21.913965,95.956223,Myanmar
MN,46.862496,103.846656,Mongolia
MR,21.00789,-10.940835,Mauritania
MT,35.937496,14.375416,Malta
MU,-20.348404,57.552152,Mauritius
MV,3.202778,73.22068,Maldives
MW,-13.254308,34.301525,Malawi
MX,23.634501,-102.552784,Mexico
MY,4.210484,101.975766,Malaysia
MZ,-18.665695,35.529562,Mozambique
NA,-22.95764,18.49041,Namibia
NE,17.607789,8.081666,Niger
NG,9.081999,8.675277,Nigeria
NI,12.865416,-85.207229,Nicaragua
NL,52.132633,5.291266,Netherlands
NO,60.472024,8.468946,Norway
NP,28.394857,84.124008,Nepal
NR,-0.522778,166.931503,Nauru
NZ,-40.900557,174.885971,New Zealand
OM,21.512583,55.923255,Oman
PA,8.537981,-80.782127,Panama
PE,-9.189967,-75.015152,Peru
PG,-6.314993,143.95555,Papua New Guinea
PH,12.879721,121.774017,Philippines
PK,30.375321,69.345116,Pakistan
PL,51.919438,19.145136,Poland
PS,31.952162,35.233154,Palestine
PT,39.399872,-8.224454,Portugal
PW,7.51498,134.58252,Palau
PY,-23.442503,-58.443832,Paraguay
QA,25.354826,51.183884,Qatar
RO,45.943161,24.96676,Romania
RS,44.016521,21.005859,Serbia
RU,61.52401,105.318756,Russia
RW,-1.940278,29.873888,Rwanda
SA,23.885942,45.079162,Saudi Arabia
SB,-9.64571,160.156194,Solomon Islands
SC,-4.679574,55.491977,Seychelles
SD,12.862807,30.217636,Sudan
SE,60.128161,18.643501,Sweden
SG,1.352083,103.819836,Singapore
SI,46.151241,14.995463,Slovenia
SK,48.669026,19.699024,Slovakia
SL,8.460555,-11.779889,Sierra Leone
SM,43.94236,12.457777,San Marino
SN,14.497401,-14.452362,Senegal
SO,5.152149,46.199616,Somalia
SR,3.919305,-56.027783,Suriname
ST,0.18636,6.613081,Sao Tome and Principe
SV,13.794185,-88.89653,El Salvador
SY,34.802075,38.996815,Syria
SZ,-26.522503,31.465866,Eswatini
TD,15.454166,18.732207,Chad
TG,8.619543,0.824782,Togo
TH,15.870032,100.992541,Thailand
TJ,38.861034,71.276093,Tajikistan
TL,-8.874217,125.727539,Timor-Leste
TM,38.969719,59.556278,Turkmenistan
TN,33.886917,9.537499,Tunisia
TO,-21.178986,-175.198242,Tonga
TR,38.963745,35.243322,Turkey
TT,10.691803,-61.222503,Trinidad and Tobago
TV,-7.109535,177.64933,Tuvalu
TW,23.69781,120.960515,Taiwan
TZ,-6.369028,34.888822,Tanzania
UA,48.379433,31.16558,Ukraine
UG,1.373333,32.290275,Uganda
US,37.09024,-95.712891,United States
UY,-32.522779,-55.765835,Uruguay
UZ,41.377491,64.585262,Uzbekistan
VA,41.902916,12.453389,Vatican City
VC,12.984305,-61.287228,Saint Vincent and the Grenadines
VE,6.42375,-66.58973,Venezuela
VN,14.058324,108.277199,Vietnam
VU,-15.376706,166.959158,Vanuatu
WS,-13.759029,-172.104629,Samoa
XK,42.602636,20.902977,Kosovo
YE,15.552727,48.516388,Yemen
ZA,-30.559482,22.937506,South Africa
ZM,-13.133897,27.849332,Zambia
ZW,-19.015438,29.154857,Zimbabwe
"""

# Common alternate names / abbreviations -> canonical name.
ALIASES = {
    "usa": "United States",
    "us": "United States",
    "u.s.": "United States",
    "u.s.a.": "United States",
    "america": "United States",
    "united states of america": "United States",
    "uk": "United Kingdom",
    "u.k.": "United Kingdom",
    "great britain": "United Kingdom",
    "britain": "United Kingdom",
    "england": "United Kingdom",
    "uae": "United Arab Emirates",
    "emirates": "United Arab Emirates",
    "drc": "Democratic Republic of the Congo",
    "dr congo": "Democratic Republic of the Congo",
    "drcongo": "Democratic Republic of the Congo",
    "congo kinshasa": "Democratic Republic of the Congo",
    "congo-kinshasa": "Democratic Republic of the Congo",
    "congo brazzaville": "Republic of the Congo",
    "congo-brazzaville": "Republic of the Congo",
    "congo": "Republic of the Congo",
    "ivory coast": "Cote d'Ivoire",
    "cote divoire": "Cote d'Ivoire",
    "burma": "Myanmar",
    "south korea": "South Korea",
    "korea": "South Korea",
    "north korea": "North Korea",
    "russia": "Russia",
    "russian federation": "Russia",
    "czech republic": "Czechia",
    "czech": "Czechia",
    "swaziland": "Eswatini",
    "macedonia": "North Macedonia",
    "holland": "Netherlands",
    "the netherlands": "Netherlands",
    "vatican": "Vatican City",
    "the gambia": "Gambia",
    "cape verde": "Cape Verde",
    "cabo verde": "Cape Verde",
    "east timor": "Timor-Leste",
    "sao tome": "Sao Tome and Principe",
    "st kitts": "Saint Kitts and Nevis",
    "st lucia": "Saint Lucia",
    "st vincent": "Saint Vincent and the Grenadines",
    "palestinian territories": "Palestine",
    "timor": "Timor-Leste",
    "turkiye": "Turkey",
    "bosnia": "Bosnia and Herzegovina",
    "trinidad": "Trinidad and Tobago",
}

EARTH_RADIUS_KM = 6371.0
ANTIPODE_KM = math.pi * EARTH_RADIUS_KM  # ~20015 km, the farthest two points can be


# --------------------------------------------------------------------------- #
# Country model
# --------------------------------------------------------------------------- #
class Country:
    __slots__ = ("code", "lat", "lon", "name")

    def __init__(self, code, lat, lon, name):
        self.code = code
        self.lat = lat
        self.lon = lon
        self.name = name


def load_countries():
    countries = []
    for line in _RAW.strip().splitlines():
        code, lat, lon, name = line.split(",", 3)
        countries.append(Country(code, float(lat), float(lon), name))
    return countries


def normalize(text):
    """Lowercase, strip accents and punctuation for forgiving matching."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.lower().strip()
    keep = []
    for ch in text:
        if ch.isalnum() or ch == " ":
            keep.append(ch)
    return " ".join("".join(keep).split())


def haversine_km(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, (a.lat, a.lon, b.lat, b.lon))
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(h))


def bearing(frm, to):
    """Compass bearing in degrees from `frm` toward `to`."""
    lat1, lat2 = math.radians(frm.lat), math.radians(to.lat)
    dlon = math.radians(to.lon - frm.lon)
    x = math.sin(dlon) * math.cos(lat2)
    y = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)
    return (math.degrees(math.atan2(x, y)) + 360) % 360


def compass_arrow(deg):
    arrows = ["N ^", "NE >", "E >", "SE v", "S v", "SW <", "W <", "NW ^"]
    labels = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    glyphs = ["↑", "↗", "→", "↘", "↓", "↙", "←", "↖"]
    idx = int((deg + 22.5) % 360 // 45)
    return glyphs[idx], labels[idx]


# --------------------------------------------------------------------------- #
# Color / heat
# --------------------------------------------------------------------------- #
class Palette:
    def __init__(self, enabled):
        self.enabled = enabled

    def wrap(self, code, text):
        if not self.enabled:
            return text
        return f"\033[{code}m{text}\033[0m"

    def fg256(self, n, text):
        if not self.enabled:
            return text
        return f"\033[38;5;{n}m{text}\033[0m"


def heat_color256(fraction):
    """Map closeness fraction (0 = at target, 1 = antipode) to a 256-color code."""
    if fraction <= 0.02:
        return 46    # bright green (essentially on top of it)
    if fraction < 0.05:
        return 196   # red — scorching
    if fraction < 0.10:
        return 202   # orange-red
    if fraction < 0.18:
        return 208   # orange
    if fraction < 0.28:
        return 214   # amber
    if fraction < 0.40:
        return 220   # yellow
    if fraction < 0.55:
        return 190   # yellow-green
    if fraction < 0.70:
        return 45    # cyan
    if fraction < 0.85:
        return 39    # blue
    return 27        # deep blue — freezing


def heat_label(dist_km):
    frac = dist_km / ANTIPODE_KM
    if dist_km == 0:
        return "CORRECT"
    if frac < 0.05:
        return "SCORCHING"
    if frac < 0.10:
        return "very hot"
    if frac < 0.18:
        return "hot"
    if frac < 0.28:
        return "warm"
    if frac < 0.40:
        return "lukewarm"
    if frac < 0.55:
        return "cool"
    if frac < 0.70:
        return "cold"
    if frac < 0.85:
        return "very cold"
    return "freezing"


# --------------------------------------------------------------------------- #
# ASCII world map
# --------------------------------------------------------------------------- #
MAP_W = 74
MAP_H = 30


def project(country):
    x = int((country.lon + 180.0) / 360.0 * (MAP_W - 1))
    y = int((90.0 - country.lat) / 180.0 * (MAP_H - 1))
    return max(0, min(MAP_W - 1, x)), max(0, min(MAP_H - 1, y))


def build_land_mask(countries):
    """Approximate continents by splatting a small disk around every centroid."""
    mask = [[False] * MAP_W for _ in range(MAP_H)]
    for c in countries:
        x, y = project(c)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ny, nx = y + dy, x + dx
                if 0 <= ny < MAP_H and 0 <= nx < MAP_W:
                    mask[ny][nx] = True
    return mask


def render_map(countries, land_mask, guesses, target, pal, revealed=False):
    """guesses: list of (Country, dist_km). Returns a printable string."""
    # Base grid: land vs ocean.
    grid = [
        ["·" if land_mask[y][x] else " " for x in range(MAP_W)]
        for y in range(MAP_H)
    ]
    dim = "\033[38;5;238m" if pal.enabled else ""
    reset = "\033[0m" if pal.enabled else ""

    styled = [[None] * MAP_W for _ in range(MAP_H)]

    # Overlay guesses, closest last so the hottest wins any cell collision.
    for country, dist in sorted(guesses, key=lambda g: -g[1]):
        x, y = project(country)
        frac = dist / ANTIPODE_KM
        color = heat_color256(frac)
        ch = "█"
        styled[y][x] = pal.fg256(color, ch) if pal.enabled else _ascii_heat(frac)

    if revealed:
        x, y = project(target)
        styled[y][x] = pal.fg256(46, "█") if pal.enabled else "@"

    lines = []
    for y in range(MAP_H):
        row = []
        for x in range(MAP_W):
            if styled[y][x] is not None:
                row.append(styled[y][x])
            elif grid[y][x] == "·":
                row.append(f"{dim}·{reset}" if pal.enabled else "·")
            else:
                row.append(" ")
        lines.append("".join(row))
    border = "+" + "-" * MAP_W + "+"
    framed = [border] + ["|" + ln + "|" for ln in lines] + [border]
    return "\n".join(framed)


def _ascii_heat(frac):
    """Fallback glyph ramp when colors are disabled."""
    if frac <= 0.02:
        return "@"
    if frac < 0.10:
        return "#"
    if frac < 0.28:
        return "*"
    if frac < 0.55:
        return "+"
    if frac < 0.70:
        return ":"
    return "."


# --------------------------------------------------------------------------- #
# Matching
# --------------------------------------------------------------------------- #
class Matcher:
    def __init__(self, countries):
        self._name_of = {normalize(c.name): c for c in countries}
        # Map each normalized alias to its canonical Country object.
        self._alias_norm = {}
        for alias, canonical in ALIASES.items():
            country = self._name_of.get(normalize(canonical))
            if country is not None:
                self._alias_norm[normalize(alias)] = country
        self._all_norm = list(self._name_of) + list(self._alias_norm)

    def resolve(self, raw):
        """Return (Country, suggestions).

        - (country, None): confident match.
        - (None, [names]): no confident match; suggestions to show.
        """
        n = normalize(raw)
        if not n:
            return None, []
        if n in self._name_of:
            return self._name_of[n], None
        if n in self._alias_norm:
            return self._alias_norm[n], None
        # Substring: unambiguous prefix/substring match.
        subs = [name for name in self._name_of if n in name]
        if len(subs) == 1:
            return self._name_of[subs[0]], None
        # Fuzzy suggestions.
        close = difflib.get_close_matches(n, self._all_norm, n=3, cutoff=0.6)
        seen, names = set(), []
        for cn in close:
            c = self._name_of.get(cn) or self._alias_norm.get(cn)
            if c and c.name not in seen:
                seen.add(c.name)
                names.append(c.name)
        for name in subs:
            c = self._name_of[name]
            if c.name not in seen:
                seen.add(c.name)
                names.append(c.name)
        return None, names[:5]


# --------------------------------------------------------------------------- #
# Game
# --------------------------------------------------------------------------- #
BANNER = r"""
   ____ _     ___  ____  _     _____
  / ___| |   / _ \| __ )| |   | ____|
 | |  _| |  | | | |  _ \| |   |  _|
 | |_| | |__| |_| | |_) | |___| |___
  \____|_____\___/|____/|_____|_____|   ASCII edition
"""

HELP = """\
How to play:
  A secret mystery country has been chosen. Type any country name to guess.
  Each guess lights up on the map, colored by how close it is to the target:

      red = very close      yellow = mid      blue = far away

  You also get the great-circle distance and a compass direction pointing
  from your guess toward the target. Keep going until you find it.

Commands:
  /help     show this help          /map    redraw the map
  /guesses  list your guesses       /give   give up and reveal the answer
  /quit     exit the game

Tip: guessed-country heat is measured from country centers, so very large
countries can read a little colder than their nearest border would.
"""


def print_feedback(country, dist, target, pal, count):
    frac = dist / ANTIPODE_KM
    color = heat_color256(frac)
    label = heat_label(dist)
    swatch = pal.fg256(color, "███")
    name = pal.fg256(color, country.name)
    if dist == 0:
        return
    glyph, compass = compass_arrow(bearing(country, target))
    print(
        f"  {swatch}  {name}  —  {dist:,.0f} km away  "
        f"[{label}]  {glyph} {compass}   (guess #{count})"
    )


def make_bar(guesses, pal):
    """A compact recent-guess proximity list, closest first."""
    lines = []
    for country, dist in sorted(guesses, key=lambda g: g[1])[:8]:
        frac = dist / ANTIPODE_KM
        filled = max(1, round((1 - frac) * 16))
        color = heat_color256(frac)
        bar = pal.fg256(color, "█" * filled) + "\033[38;5;238m" + \
            ("░" * (16 - filled)) + ("\033[0m" if pal.enabled else "")
        if not pal.enabled:
            bar = "#" * filled + "-" * (16 - filled)
        lines.append(f"  {bar}  {country.name:<26} {dist:>7,.0f} km")
    return "\n".join(lines)


def play(args):
    countries = load_countries()
    land_mask = build_land_mask(countries)
    matcher = Matcher(countries)
    pal = Palette(enabled=args.color)

    rng = random.Random(args.seed) if args.seed is not None else random.Random()
    target = rng.choice(countries)

    print(pal.fg256(45, BANNER))
    print(f"  {len(countries)} countries in play. A mystery country awaits.")
    print("  Type a country name to guess, or /help for commands.\n")

    guesses = []
    guessed_codes = set()

    def redraw():
        print()
        print(render_map(countries, land_mask, guesses, target, pal))
        if guesses:
            print()
            print(make_bar(guesses, pal))
        print()

    while True:
        try:
            raw = input(pal.fg256(220, "  guess> ")).strip()
        except (EOFError, KeyboardInterrupt):
            print("\n  Bye! The country was " + pal.fg256(46, target.name) + ".")
            return

        if not raw:
            continue

        low = raw.lower()
        if low in ("/quit", "/q", "/exit"):
            print("  Bye! The country was " + pal.fg256(46, target.name) + ".")
            return
        if low in ("/help", "/h", "/?"):
            print(HELP)
            continue
        if low in ("/map", "/m"):
            redraw()
            continue
        if low in ("/guesses", "/g", "/list"):
            if guesses:
                print(make_bar(guesses, pal))
            else:
                print("  No guesses yet.")
            continue
        if low in ("/give", "/giveup", "/reveal"):
            print("\n  The mystery country was " + pal.fg256(46, target.name) + ".")
            print(render_map(countries, land_mask, guesses, target, pal, revealed=True))
            return

        country, suggestions = matcher.resolve(raw)
        if country is None:
            if suggestions:
                print("  Unknown country. Did you mean: " + ", ".join(suggestions) + "?")
            else:
                print("  Unknown country. Try /help, or check your spelling.")
            continue

        if country.code in guessed_codes:
            print(f"  You already guessed {country.name}.")
            continue

        dist = haversine_km(country, target)
        guesses.append((country, dist))
        guessed_codes.add(country.code)

        if country.code == target.code:
            redraw_win(countries, land_mask, guesses, target, pal, len(guesses))
            return

        print_feedback(country, dist, target, pal, len(guesses))
        redraw()


def redraw_win(countries, land_mask, guesses, target, pal, count):
    print()
    print(render_map(countries, land_mask, guesses, target, pal, revealed=True))
    print()
    closest = min((d for c, d in guesses if d > 0), default=0)
    star = pal.fg256(46, "★")
    print(f"  {star} Correct! The country was {pal.fg256(46, target.name)}.")
    plural = "guess" if count == 1 else "guesses"
    print(f"  You found it in {count} {plural}.")
    if count == 1:
        print("  Incredible — first try!")
    elif count <= 4:
        print("  Excellent geography.")
    elif count <= 8:
        print("  Nicely done.")
    print()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Globle — ASCII country guessing game.")
    parser.add_argument("--no-color", dest="color", action="store_false",
                        help="disable ANSI colors")
    parser.add_argument("--seed", type=int, default=None,
                        help="seed the mystery country for a reproducible game")
    parser.set_defaults(color=None)
    args = parser.parse_args(argv)

    if args.color is None:
        # Auto: color on if stdout is a TTY and NO_COLOR is unset. FORCE_COLOR
        # overrides (handy for piping into `less -R` or for tests).
        if os.environ.get("FORCE_COLOR"):
            args.color = True
        else:
            args.color = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None

    try:
        play(args)
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()
