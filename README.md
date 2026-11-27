# The World in One Picture — 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/1touhou/world-news-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/1touhou/world-news-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

One image summing up the world news of Friday, 27 November 2026: six stories
from six beats, drawn as a newspaper front page by `main.py` (Python 3.13
standard library only, no fonts loaded from disk).

![27 November 2026 news image](entry.png)

## The six stories

1. **Ukraine** — Trump tells Putin to pull back: Trump says he urged Putin in
   China to end military aggression in Europe, while Zelenskyy warns Russia is
   readying a new mass strike.
2. **Gulf** — Drone strike kills two in Kuwait: two Italian technicians die in
   a drone attack on a Kuwaiti facility; Iran denies responsibility.
3. **USA** — Thanksgiving storm cuts power: about 400 flights cancelled, over
   2,000 delayed, and 724,000 homes without power.
4. **Media** — Cyberattack hits news agency AFP: AFP takes its Forum content
   platform offline after an overnight attack; who is behind it is unknown.
5. **Europe** — EU split over a 45 billion euro Ukraine loan: leaders struggle
   at a Brussels summit; 24 states back the plan.
6. **Justice** — Duterte faces ICC trial Monday: the ex-president goes on trial
   in The Hague over drug-war killings, as families of victims travel to attend.

## How it is made

`main.py` rasterises the page into an RGB buffer — masthead, six story bands
with pictograms, section tags, headlines and summaries — using a small 5x7
bitmap alphabet defined in the code, then encodes a 1024x1024 PNG with
`zlib` + `struct`. Run it with:

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Both runs write byte-identical output.
