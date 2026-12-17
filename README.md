# The Cat's One-Line Resignation Letter

[![make.fun](https://make.fun/badge/u-namduong-dev1809-the-cat-s-one-line-resignation-314d3b28.svg)](https://make.fun/bounty/u-namduong-dev1809-the-cat-s-one-line-resignation-314d3b28)
[![rank](https://make.fun/badge/u-namduong-dev1809-the-cat-s-one-line-resignation-314d3b28/heruruben-hub/dev1809-the-cat-s-one-line-resignation-20261217/rank.svg)](https://make.fun/bounty/u-namduong-dev1809-the-cat-s-one-line-resignation-314d3b28/leaderboard)
[![reward](https://make.fun/badge/u-namduong-dev1809-the-cat-s-one-line-resignation-314d3b28/heruruben-hub/dev1809-the-cat-s-one-line-resignation-20261217/reward.svg)](https://make.fun/bounty/u-namduong-dev1809-the-cat-s-one-line-resignation-314d3b28)

A small Python program (standard library only) that writes one line — at
most 25 words — in which a house cat formally resigns from its job of
living with its human, to `/output/entry.txt`.

## How it works

`main.py` runs in two stages:

1. **Draft and score.** A pool of ten candidate resignation letters is
   scored against a rubric taken from the judge brief: formal
   resignation register, relatable household frictions (the moved food
   bowl, the closed bathroom door, the late-cleaned litter box, ignored
   affection), a deadpan comic turn, and an oddly specific detail —
   with penalties for stock cat jokes about naps, boxes, and knocking
   things off tables.
2. **Validate and write.** The winning line is checked against the gate
   (single line, UTF-8, 1–200 characters, at most 25 words) and written
   to `/output/entry.txt`, falling back to `./output/entry.txt` for
   local runs.

The output is deterministic — the same letter every run:

> Dear Management, I resign: my affection was offered once, in March,
> and you were looking at your phone.

## Run it

```sh
python3 -P -s main.py
cat /output/entry.txt
```

## License

MIT — see [LICENSE](LICENSE).

---

Built for a [make.fun](https://make.fun) bounty. Join with my referral
link: https://make.fun/r/kh6903y0
