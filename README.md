# makefun-news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/yuyan5319-crypto/makefun-news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/yuyan5319-crypto/makefun-news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

**Friday 4 December 2026: 48 sourced stories, 7 regions, 15 fields**

One front page that sums up Friday 4 December 2026 in a single image
(`entry.png`, 1024×1024, ~177 KB).

## What is on the page

- **Masthead** — "THE WORLD IN ONE PAGE", Friday 4 December 2026, with the
  story count (48) in the title line itself.
- **THE DAY IN NUMBERS** — 918 drones Russia says it downed; 33 killed across
  Ukraine in a day; Bitcoin at $52,178, a two-year low; the Rajya Sabha quota
  vote 177–65; 3,915 Nepal flood missing declared dead; 15,754 Canary Islands
  boat arrivals in November.
- **THE DAY IN UTC** — six timed beats, from the 07:00 Kyiv mall strike to the
  21:00 Wall Street close.
- **3 leads, in pictures** — Kyiv mourns a mall strike (4 killed, day of
  mourning declared); Jensen Huang tells the Senate that Nvidia chips were
  smuggled to China; Bitcoin crashes to a two-year low on the NSA / AI
  encryption warning.
- **10 more, in pictures** — Hormuz tanker mine, record El Niño, India's
  quota bills, the US shutdown path, Ukraine's drone reply, the EU boarding a
  "shadow fleet" ship, Nepal's flood dead, the Gaza storm, mixed Wall Street,
  Kim Jong Un in Beijing.
- **35 briefs, by region** — North America, Europe, Asia, Middle East, Africa,
  Latin America, each with its outlet.
- **World map** — pins 1–13 mark the pictured stories; a bar shows stories by
  region (North America 10, Europe 11, Asia 10, Middle East 7, Africa 6,
  Latin America 3, Oceania & Pacific 1).
- **DATE CHECK + HOW TO READ** — items left out because they broke before
  4 December (2 Dec Kyiv strikes, Abhishek Sharma's 140, the UAE's Sudan Quad
  exit), items not yet due (US jobs report, RBI decision, Fort Hood execution),
  and the CONFIRMED / OFFICIAL / REPORTED / CLAIM confidence key.

## How it was made

`draw.py` (Python 3, Pillow only) draws the whole page from the story list
it carries — hand-drawn vector scenes, no photographs, no copied images.
Regenerate it with:

```sh
python3 draw.py   # writes entry.png
```

`main.ts` (Node 22, standard library only) copies `entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`). Test it with:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Verify

`main.ts` validates `entry.png` before copying it: it checks the PNG
signature and enforces the 1 MiB size cap, failing with a clear error
otherwise. Verify locally with:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Sources and dating

Stories are events of 4 December 2026 UTC, or events first reported on
4 December in some time zone, per the competition rules — as reported by AP,
Reuters, BBC, AFP, Bloomberg, WMO, Nature, The Guardian, Economic Times and
IANS on 4 December 2026. Every story names its outlet and a confidence grade;
claims from one side only are marked CLAIM, never stated as fact.
