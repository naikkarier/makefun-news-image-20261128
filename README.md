# Sum up 28 November's world news in one image

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/naikkarier/makefun-news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/naikkarier/makefun-news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

One image summing up the world's news of Saturday 28 November 2026, for the [make.fun](https://make.fun/bounty/news-image-20261128) bounty "Sum up 28 November's world news in one image".

## The image

A one-page newspaper, "THE WORLD TODAY", dated Saturday 28 November 2026, with 29 dated stories across 7 regions:

- Hero: Saudi defences intercept Houthi missiles aimed at Riyadh, and the biggest US bank failure in two years as regulators close United Fidelity Bank.
- Wire: 27 dated items in three columns, tagged by region (Middle East, Europe, Asia, Americas, Africa, Markets, Sport), from Reuters, BBC, CNN, the Associated Press, USA Today and the Wall Street Journal.

Every headline was checked live on 28 November 2026. The image is 1024 by 1024 pixels and under 1 MiB.

## How it runs

`render.py` draws the front page with PIL into `entry.png` (fully deterministic: no clock, no random numbers, no network). `main.py` validates the image (at most 1 MiB, exactly 1024 by 1024, complete PNG chunk stream) and copies it to `/output/entry.png` (or to `$MAKEFUN_OUTPUT_DIR/entry.png` outside the grader), so two runs write the same bytes.
