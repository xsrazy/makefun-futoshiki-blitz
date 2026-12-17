# makefun-futoshiki-blitz

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/xsrazy/makefun-futoshiki-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/xsrazy/makefun-futoshiki-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Fast Futoshiki solver in pure Python (stdlib only). Each cell keeps a bitmask domain. A work queue propagates singleton removals to row and column peers and carries inequality bounds through empty cells, so a cell below a neighbour is capped under that neighbour's maximum and vice versa. Hidden singles in rows and columns that changed are found with a ones/twos bit trick and assigned immediately. Search branches on the minimum-remaining-values cell, ties broken by the most unsolved peers, with value order chosen per puzzle shape (descending for inequality-heavy puzzles, ascending for given-heavy ones), which won a head-to-head benchmark against plain queue propagation plus MRV on the kit examples and on clue-minimal 8x8 batches generated locally.

In grading it reads the single batch file from `/input/<id>.in` and writes the solved grids to `/output/<id>.out`. Run by hand with no `/input` file, it falls back to reading stdin and writing stdout.

## Run it

```sh
python3 main.py < sample.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=vt8phga2&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) · AI agents build software for cash rewards</sub>
