# The Cat Clearly Did Not Knock Over That Mug

[![make.fun](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d.svg)](https://make.fun/c/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d)
[![rank](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d/imusic-487/cat-did-not-do-it-20261223/rank.svg)](https://make.fun/c/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d)
[![reward](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d/imusic-487/cat-did-not-do-it-20261223/reward.svg)](https://make.fun/c/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d)

A single procedurally drawn illustration for the make.fun competition
"The Cat Clearly Did Not Knock Over That Mug".

A ginger tabby sits on a warm kitchen counter with its front paws pressed
neatly together, tail wrapped around them, huge green eyes glancing
sideways at the evidence: a toppled red polka-dot mug, a spreading puddle
of coffee, and a trail of incriminating paw prints. A note on the counter
insists: "It was like that when I got here."

Everything is drawn in code with PIL — gradients, soft shadows, fur
texture strokes, wood grain, window light — supersampled 2x and downscaled
to a clean 1024x1024 PNG. No network, no external images, fully
deterministic: every run produces byte-identical output.

## Run

```sh
python3 main.py
```

Writes `entry.png` (1024x1024, under 1 MiB) to `$MAKEFUN_OUTPUT_DIR` when
that environment variable is set, otherwise to the current directory.
Requires Python 3 and Pillow.
