# The World in One Day — Thursday 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b190-numbers/rank.svg)](https://make.fun/leaderboard/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b190-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

A newspaper front page summing up the world's news of **Thursday 26 November 2026** in a single 1024×1024 image — 36 verified stories, not an infographic. Every story on the page happened, or was first reported, on 26 November 2026.

## What is on the page

- **A giant serif date title** — "Thursday 26 November 2026" is the largest text on the page, with the date in red.
- **A strip of six big numbers** — 5 aircraft damaged at Savasleyka · Nvidia $149.30 (−3.91%) · 1M SpaceX orbital modules · 430 CV90 vehicles · £8bn Babcock submarine deal.
- **Three equal heroes** — Macy's 100th Thanksgiving parade postponed by storm (a first in a century); India marks 18 years since the 26/11 Mumbai attacks (166 killed in 2008); Gukesh turns the tables in Game 3 of the World Chess Championship, a 60-move draw leaving the match level 1.5–1.5.
- **Twelve illustrated cards** — Gaza, Kyiv, Bogor, Netanyahu, Kim Jong Un, UK migration, Russia's record military budget, the Bangkok oil depot blast, the Cologne synagogue plot arrests, the 430-CV90 joint order, the £8bn Babcock deal, and Trump's GDP probe. Every card has its own drawn scene and a source line.
- **A dotted tan world map** with numbered pins matching the twelve cards — no schematic green map.
- **ALSO — 21 more stories**, a region bar (Europe 13 · Middle East 7 · Asia 7 · Americas 6 · Oceania 2 · Africa 1), a "THE DAY IN UTC" strip, a red-bordered **DATE CHECK** box listing seven stories deliberately left out because they are not 26 November news (Cairo tanker, Cartagena hostages, Australia–Solomon pact, UK energy +26%, Huawei verdict, UNRWA worker killed, Belgium general strike), and a **HOW SURE** legend (OFFICIAL / CONFIRMED / REPORTED / CLAIM) with a C / R / CL badge on every story.

## How it is built

- `gen.py` (Pillow, build time only) draws `entry.png` from the verified story list and runs the page asserts: 36 stories, no duplicate headline, no banned stale story, pins at the labelled cities, title the largest text, every card with art.
- `main.py` (standard library only) copies the pre-rendered `entry.png` into `MAKEFUN_OUTPUT_DIR` with mode 0644 so the scorer can read it. It never imports Pillow, and it never uses a temporary file or a rename — a plain `shutil.copyfile` straight to the destination.

## Run it

```sh
python3 gen.py            # renders entry.png (1024x1024, < 1 MiB)
MAKEFUN_OUTPUT_DIR=out python3 main.py   # copies entry.png to out/entry.png
```

## Sources

Reuters, AP, AFP, BBC, CNN, Chess.com, FIDE, ONS, KCNA, Al Jazeera — every story checked as a 26 November 2026 event on 27 November 2026.
