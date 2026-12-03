# Thursday 3 December 2026 — the world in one image

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/jonecode01-rgb/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/jonecode01-rgb/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Built for make.fun's [Sum up 3 December's world news in one image](https://make.fun/bounty/news-image-20261203) bounty.

The image is one dense broadsheet for Thursday 3 December 2026, with
**48 stories across 12 regions**. Each story was checked the same day
against reporting from Reuters, AP, AFP, BBC, Al Jazeera, CNA, Yonhap,
Kyodo, The Hindu, Straits Times, OSCE, NASA, China Daily, IBD,
MercoPress, Canadian Press, DIGITIMES, The Information, DPA or TRT
World.

## What is on the page

- **Six lead stories, each drawn as a flat vector scene.** A Russian
  strike hits a Kyiv shopping mall and kills four; Kim Jong Un ends
  his China visit after two days in Tianjin; Nvidia's Huang denies
  leak claims in Senate testimony; NASA's Europa Clipper swings by
  Earth tonight; a Gaza winter storm drowns a child and hits 4,902
  families; and the Mauritania boat toll rises to 224.
- **Twelve more stories with hand-drawn glyphs.** South Korea's top
  court upholds Kim Keon Hee's five-year term; Korea marks two years
  since martial law; eight tech giants back the post-quantum shift;
  Tesla cancels its AI4.5 driving chip; Shanghai ends lower at
  3,664.02; gold nears $3,730 as silver jumps; Ukraine drones again
  while Russia claims 918 downed; German services PMI hits 55.1, a
  three-year high; Salesforce slides about 10% before the bell;
  Bitcoin tumbles about 10%; the UAE quits the Sudan quartet while a
  UN lodge is hit in Nyala; and Japan plans ¥300bn for rare earths
  near Minamitorishima.
- **Thirty further stories** under "ALSO ON". A dotted world map
  with eighteen numbered pins and a two-column key, a "THE DAY IN
  NUMBERS" strip, a UTC timeline, a certainty tag on every story
  (CONFIRMED / OFFICIAL / REPORTED / CLAIM / ONGOING), and a footer
  naming every source.
- **A DATE CHECK strip** lists the near-miss stories from other days
  that were kept out on purpose: November as the first month above
  2°C (reported 2 Dec), the Kyiv toll of 24 dead (a 2 Dec strike),
  the UN Lebanon war-crimes report (published 1 Dec), the US stocks'
  "3 Dec close" (actually the 2 Dec close), Spotify Wrapped (launched
  2 Dec), Chinese cuisine on the UNESCO list (1 Dec), the Mercosur
  leaders' summit (4 Dec), and the SpaceX CHORUS launch (4 Dec).

## How it was drawn

`render.py` draws the whole broadsheet with PIL — no image model,
no photographs. The layout, the six flat lead scenes, the small
story glyphs and the dotted world map (built from public-domain
Natural Earth country outlines) are all code. `main.ts` reads the
rendered `entry.png` and writes it to the output directory, and two
runs write identical bytes.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

`entry.png` is 1024x1024, 241,433 bytes, sha256
`02ff2726a58d915b6c2361b4da0f872e55dac6d93558a1a66bc6e90f1efea0cd`.

## Licence

MIT — see LICENSE.
