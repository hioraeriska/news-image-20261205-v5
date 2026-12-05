[![news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/c/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/hioraeriska/news-image-20261205-v5/rank.svg)](https://make.fun/c/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/hioraeriska/news-image-20261205-v5/reward.svg)](https://make.fun/c/news-image-20261205)

# The World — Saturday 5 December 2026

A one-image newspaper front page summing up 5 December 2026: **29 stories,
6 continents, every story dated 5 December 2026.**

## What is in the image

- 11 numbered main stories in a 3+4+4 grid, each with a literal flat-vector
  illustration, a red tag carrying an exact timestamped figure, a
  WHY IT MATTERS note, a source line and a status pill
  (CONFIRMED / OFFICIAL / TODAY).
- 18 more numbered stories (12–29), including Bitcoin's crash to a
  $41,541 low, down 16.8% in 24 hours.
- A 6-figure stat strip, a 6-point UTC timeline, a pinned world map
  (pins 1–11), and a DATE CHECK strip naming the big 4 December stories
  that were deliberately left out (F-16 down, Putin–Modi Delhi deals,
  Mauritania boat, Beirut grenade).
- Sources on every card: Reuters, AP, AFP, BBC, Guardian, PTI, Ukrenergo,
  IAEA, IEC, BoM, SAWS, UEFA, CoinGlass, FIDE, F1 and more. All figures
  were checked live on 5 December 2026.

## How it is made

`draw.py` renders `assets/entry.png` (1024×1024) with Pillow and DejaVu
fonts. Every scene is painted on its own layer and clipped strictly
inside its card, so no illustration can bleed outside its box.
`main.py` (stdlib only) copies the finished image into the output
directory. Rendering is deterministic: two runs produce byte-identical
output.

## Entry

- Competition: `news-image-20261205` — "Sum up 5 December's world news
  in one image" ($100, Top 50).
- Owner: [@hioraeriska](https://make.fun/c/news-image-20261205)
- License: MIT — see `LICENSE`.
