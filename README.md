[![make.fun · u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![rank](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/Masque999/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/rank.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![reward](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/Masque999/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/reward.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)

# Sofa Fluff Denial: Pairwise Image Judge

A pure-stdlib Python program that draws an original editorial-cartoon
1024x1024 PNG: a golden retriever sitting proudly amid exploded sofa
cushion fluff, insisting it has never met this sofa. The scene includes
the torn teal sofa, flying feathers, a fluff hat, a "BEFORE" portrait of
the intact sofa, and a hand-lettered NOT GUILTY sign.

It renders at 2x with its own scanline rasterizer, box-downsamples, and
writes `entry.png` to the output directory (`MAKEFUN_OUTPUT_DIR`,
default `/output`), then reads the file back to verify it. Running it
twice produces byte-identical output (about 67 KB, under the 1 MiB cap).

## Run it

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py
```
