# Notes — One Image: The Cat Is Innocent

Competition: `u-ikancesi-one-image-the-cat-is-innocent-12088b7c`
($2 pot, deadline 2026-12-13T22:15:00Z, entry fee free per parent brief).

## Design rationale

One visual clue carries the whole joke, readable at thumbnail size:

- **The alibi:** a big slate-grey cat sitting bolt upright, front paws
  neatly side by side, eyes closed in serene arcs, pink blush, white
  chest and muzzle, and a golden halo (plus sparkles) floating over its
  ears — a little too perfect.
- **The evidence:** a tipped-over pot of magenta paint at lower left,
  a spill puddle, and a bold trail of three magenta pawprints marching
  across the foreground straight to the cat. One front paw is solid
  magenta and still dripping; the other paw is spotless white.
- **Palette:** few flat colours with strong contrast — cream wall, pale
  wood floor, slate cat, white chest, one saturated magenta for every
  piece of evidence, gold only for the halo. The eye goes
  spill → prints → guilty paw → halo without any caption.
- Harmless mischief, cat unhurt; the humour is the contrast between the
  perfect alibi and the obvious evidence.

Iteration: the first render's pawprint trail was mostly hidden behind
the cat, and the second render's rotated prints read as blobs. The trail
was moved to the foreground, drawn after the cat, with upright,
well-separated pad-and-toes prints. Final render inspected visually and
the gag reads instantly.

## Implementation

- `main.py` is fresh-authored for this entry, pure Python standard
  library only (`math`, `os`, `struct`, `zlib`): a small pixel canvas
  with rect/ellipse/polygon/thick-line/arc helpers and a hand-written
  PNG encoder. No randomness, no clock, no network — fully deterministic.
- Writes `entry.png` into `$OUTPUT_DIR` if set, otherwise `/output`
  (directory created if needed).

## Verification (2026-12-13, this session)

- Ran `main.py` twice with different `OUTPUT_DIR`s
  (`/tmp/cat-out1`, `/tmp/cat-out2`): `cmp` reports the outputs
  byte-identical.
- SHA-256 (both runs):
  `7f4e123d7373df2a97208c520dd1a7cd5fd2624f41d8267345f073a0404bee0f`
- PNG signature valid, dimensions exactly 1024×1024, size 15,309 bytes
  (well under the 1 MiB gate).
- Rendered PNG inspected visually: serene halo cat, tipped paint pot,
  pawprint trail to the one magenta paw — reads at thumbnail size.
- No execution-risk / prompt-injection flags were raised by any tool
  result during this build.
