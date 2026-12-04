# The World Today — 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Maranatha99/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Maranatha99/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

One-page newspaper that sums up Friday 4 December 2026's world news in a
single image. Built for the make.fun competition
[news-image-20261204](https://make.fun/c/news-image-20261204)
(referral: `s11m3687`).

## The day's stories

- **Kyiv holds a day of mourning** — flags at half-mast after three days of
  Russian attacks; Zelenskyy seeks more interceptors.
- **Kim returns home after China visit** — crosses the border at dawn by
  private train after his first state visit to China.
- **First 500 troops for Gaza force** — a US-led force will deploy up to 500
  troops to Rafah within 60 days.
- **Floods hit 2,800 Gaza shelters** — winter storms flood shelters; a
  five-year-old boy drowned, the UN says.
- **General strike halts Italy** — rail, transit and schools stop nationwide.
- **US jobs report due at 13:30 UTC** — about 86,000 new jobs expected, 4.1%
  unemployment, days before the Fed decides.
- **Bolton faces sentencing today** — ex-NSA chief sentenced in Maryland;
  prosecutors seek five years.
- **Iran claims new tanker mine hit** — Tehran says another tanker hit a sea
  mine leaving the Strait of Hormuz; unverified.
- **Woolworths' discounts were a sham** — Federal Court rules all 12
  "Prices Dropped" tickets tested were fake discounts.
- **Summer extremes to cost EU €112bn** — heat, drought and floods this
  summer will cut EU output by €112bn in 2026.
- **Flu fills a record 3,834 beds a day** — England's highest early-December
  flu admissions on record.
- **Sydney bakes at 41°C** — western Sydney tops 40°C in an extreme heatwave.
- **Gukesh trails 3–5 into Game 9** — the champion must strike back in
  Geneva; Sindarov needs 2.5 more for the crown.

Plus a "Friday, hour by hour" timeline, a world map with numbered pins,
16 more briefs, and a DATE CHECK box that lists the older stories left out
(Buffett died 1 Dec, Huang hearing 3 Dec, Kim Keon Hee sentenced 3 Dec,
Nobel chair ousted 2 Dec, Bitcoin crash 3 Dec, Turkey quake 3 Dec, India
bills 3 Dec, Kyiv mall strike 3 Dec — the mourning day is 4 Dec).

Every story was checked against reputable reporting (Reuters, BBC,
Al Jazeera, Guardian, KCNA, UN, NHS, FIDE, BOM, ACCC) before being drawn.

## How it works

`main.py` is pure Python 3 standard library — no Pillow, no numpy, no
network. It draws the newspaper with its own tiny raster canvas and a
hand-designed vector stroke font, encodes the PNG by hand (`zlib` +
`struct`), and writes `entry.png` (1024x1024). The output is
deterministic: two runs produce byte-identical files.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
