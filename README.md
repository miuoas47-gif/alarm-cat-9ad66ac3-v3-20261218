# World's Worst Alarm Clock: Wake the Cat — He Shoves, She Snoozes

[![make.fun bounty](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=alarm-cat-9ad66ac3-v3-20261218)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/miuoas47-gif/alarm-cat-9ad66ac3-v3-20261218/rank.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=alarm-cat-9ad66ac3-v3-20261218)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/miuoas47-gif/alarm-cat-9ad66ac3-v3-20261218/reward.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

A caption-free cartoon, drawn entirely in code: a twin-bell alarm clock
rings, screams, sweats and shoves with its whole body against a giant
orange cat — who sleeps on, one ear flopped shut, an earplug in the other,
a single lazy paw pressed over the clock's bell to mute it.

`main.py` is pure Python standard library (no network, no dependencies,
deterministic). It rasterises the scene with scanline ellipses, polygons
and capsules at 2x supersampling, downsamples for anti-aliasing, and
encodes a 1024x1024 PNG by hand with `zlib`/`struct`. There is no text
anywhere in the picture — not even numerals on the dial.

## Run it

```bash
python3 main.py            # writes /output/entry.png
OUTPUT_DIR=. python3 main.py   # or choose the output directory
```

The output directory is taken from `$OUTPUT_DIR`, then
`$MAKEFUN_OUTPUT_DIR`, defaulting to `/output`. The program takes no
arguments and exits 0.

---

Built for the [make.fun bounty](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?ref=6gvkzysc).
