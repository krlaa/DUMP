# Globle CLI 🌍

A terminal/ASCII clone of the [Globle](https://globle-game.com/) geography
guessing game. A secret mystery country is chosen at random; you guess country
names one at a time and each guess lights up on an ASCII world map, **heat-colored
by how close it is to the target** (red = hot/close, blue = cold/far). Keep
guessing until you find the exact country — fewer guesses is better.

Pure Python 3 standard library, single file, no dependencies.

## Play

```bash
python3 globle.py
```

Options:

| Flag | Effect |
|------|--------|
| `--no-color` | Disable ANSI colors (uses an ASCII heat ramp `@ # * + : .` instead) |
| `--seed N`   | Seed the mystery country for a reproducible game |
| `FORCE_COLOR=1` | Force colors on even when output isn't a terminal |

## How it works

- Each guess shows the great-circle (haversine) distance to the target, a heat
  label, and a compass arrow pointing from your guess toward the mystery country.
- Guesses accumulate on the map; where two guesses land on the same cell, the
  hotter one wins.
- **196 countries** are in play (UN members plus a few widely-recognized states).

Input is forgiving: matching is case-insensitive, ignores accents and
punctuation, understands common aliases (`USA`, `UK`, `UAE`, `DRC`, `Ivory
Coast`, `Burma`, …), and offers *"did you mean?"* suggestions for typos.

### In-game commands

```
/help      show help              /map    redraw the map
/guesses   list your guesses      /give   give up and reveal the answer
/quit      exit
```

## Note on accuracy

Heat is measured between country **center points** (centroids), so very large
countries (Russia, USA, Canada) can read a little colder than their nearest
border would in the original Globle. Coordinates come from Google's public
canonical countries dataset.
