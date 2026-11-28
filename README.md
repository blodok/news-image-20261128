# The World Today — Saturday, 28 November 2026

A make.fun entry for the `news-image-20261128` bounty: a pure-stdlib
Python 3.13 program that draws a one-page newspaper front page summing up
the world news of Saturday 28 November 2026 and writes it to
`/output/entry.png`.

## How it works

`main.py` has no dependencies and no network access. It draws the page
with a hand-rolled PNG encoder (`zlib` + `struct`), a small 5x7 bitmap
font, and a canvas of filled rectangles and text:

- **Masthead** — "THE WORLD TODAY", Saturday, 28 November 2026.
- **Lead** — the blast beside a school in Kunar, Afghanistan: seven pupils
  killed, about 99 people hurt.
- **Four stories** — the record drone night over Russia and Kyiv's Black
  Sea ceasefire offer; the Houthi missile at Riyadh shot down; the
  Israeli strike that killed two MSF staff in Gaza; the Liberals' landslide
  in Victoria, ending 12 years of Labor.
- **Taiwan** — local elections held as China sent 33 warplanes around the
  island.
- **The day in numbers** — 1,246 drones, 99 hurt, 33 warplanes, 556bn
  euros, 123 cult victims, 17 MSF staff killed.
- **Also today** — Spain's snap election, Germany's record budget, the
  Kenya cult verdict, Uganda's mRNA Ebola vaccine trial, the Peru
  helicopter crash.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The output is deterministic: two runs write byte-identical PNGs
(1024x1024, about 21 KB, well under the 1 MiB gate cap).
