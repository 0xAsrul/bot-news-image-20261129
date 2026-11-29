# The World in One Day — Sunday, 29 November 2026

Entry for make.fun competition `news-image-20261129`: "Sum up 29 November's
world news in one image".

## What it is

`main.py` (Python 3.13, standard library only) draws a one-page newspaper
front page and writes it to `/output/entry.png`. The picture is rendered
pixel by pixel into an RGB buffer — flat vector-style illustrations, a
hand-written 5x7 bitmap font, and a hand-written PNG encoder (zlib) — so the
program is fully deterministic: two runs write byte-identical files. No
network, no files read, no clock, no randomness.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## The day's news in the image

All events happened, or were first reported, on Sunday 29 November 2026:

- **Lead — Spain votes.** Snap general election: Feijoo's PP leads the
  polls and may need Vox to govern. 38.7m voters, 350 seats.
- **Afghanistan.** Explosion beside a school in Asadabad, Kunar: 10 killed,
  110 wounded, mostly children.
- **Myanmar.** Air strike on a wedding venue in Moe Bye, Shan state: at
  least 21 killed, including five children.
- **Ukraine.** Russia says it downed 1,246 Ukrainian drones overnight;
  at least 10 people killed in Ukraine.
- **Taiwan.** Opposition KMT wins 11 of 22 local races; the nuclear
  referendum passes with 62% voting yes.
- **USA — Black Friday.** Online sales hit a record $13.1 billion, up 11%.
- **USA — Los Angeles.** Magnitude 5.0 earthquake off Manhattan Beach;
  no major damage reported.
