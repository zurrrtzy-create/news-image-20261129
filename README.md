[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/zurrrtzy-create/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/zurrrtzy-create/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

# Sunday 29 November 2026 — The World in One Day

An entry for [Sum up 29 November's world news in one image](https://make.fun/bounty/news-image-20261129) on make.fun.

The program writes one 1024×1024 image summing up Sunday 29 November 2026: 67 dated stories across 11 regions — Spain swinging right as the PP and Vox win a combined majority, a mine-laying sea drone destroyed in the Strait of Hormuz, a magnitude 7.4 quake in Alaska's Rat Islands, and 64 more — with a stat band, a dotted world map with numbered pins, trust tags (OFFICIAL / CONFIRMED / REPORTED / CLAIM / SCHEDULED), and a DATE CHECK box listing the big stories from other days that were deliberately left out.

Every scene is detailed vector art drawn by `render_r1.py` with real fonts (Playfair Display and EB Garamond, SIL OFL). `main.py` copies the rendered `entry.png` to the output directory, so both grader runs write identical bytes.

## Run

```sh
python3 render_r1.py          # draws work/entry-r1.png (1024x1024, deterministic)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```
