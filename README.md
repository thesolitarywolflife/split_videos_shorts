# Split Videos for YouTube Shorts

Python utilities that use **FFmpeg** to split long videos into clips for YouTube — either **landscape** (original aspect ratio) or vertical **9:16** Shorts — with optional **“Part N”** labels and a promotional **end card**.

## Scripts in this folder

| Script | What it does |
|--------|----------------|
| `split_video.py` | Splits source video into **3-minute** segments with **stream copy** (fast; keeps original aspect ratio). |
| `split_video_parts_with_end_card.py` | **Landscape / long-form:** **2m 50s** content + **10s** end card = **3:00** per file; **“Part N”** label + end card; keeps source resolution. Output: `Clip_Part_01.mp4`, … |
| `split_video_shorts.py` | One-pass split into **3-minute** vertical Shorts (**1080×1920**), re-encoded. |
| `split_video_shorts_parts.py` | Same as above but **~3 minutes per part**, with a **“Part N”** overlay for the first 10 seconds of each clip. |
| `split_video_shorts_parts_with_end_card.py` | **Recommended for Shorts:** **2m 50s** of content per file + **10s** end card = **3 minutes** total; part label + `kailasha_shorts_end_card.png`; vertical **1080×1920**. |

## Quick start

1. Complete setup in [PREREQUISITES.md](PREREQUISITES.md).
2. Edit **`video_settings.ini`** (input video, output folder, filename prefix, end-card path).
3. Run `python3 run_from_config.py shorts-end-card` or see [HOW_TO_USE.md](HOW_TO_USE.md).

Use **`run_from_config.py`** to pick which split job to run. Split scripts already name outputs from `output_filename_prefix` in the ini (e.g. `shorts_part_01.mp4`), so you usually do not need a separate rename step.

## FFmpeg location

The main scripts expect FFmpeg at:

```text
~/bin/ffmpeg
```

Verify on macOS:

```bash
which ffmpeg
# /Users/<you>/bin/ffmpeg
```

Ensure `~/bin` is on your `PATH` (common in `~/.zprofile` or `~/.zshrc`):

```bash
export PATH="$HOME/bin:$PATH"
```

## End card image

`split_video_parts_with_end_card.py` and `split_video_shorts_parts_with_end_card.py` load `kailasha_shorts_end_card.png` from **this same directory**. The landscape script scales the card to your video’s resolution; the Shorts script scales to **1080×1920**. Replace the PNG or change `END_CARD_IMAGE` in the script if you use different artwork.

## Requirements at a glance

- macOS (paths in the scripts are written for Mac; Linux works if you adjust paths)
- **Python 3** (stdlib only — no `pip` packages)
- **FFmpeg** with `libx264`, AAC, and `drawtext` (needs a font; **Arial** is used for part labels)

See [PREREQUISITES.md](PREREQUISITES.md) for install steps and troubleshooting.

## License

Use and adapt for your own projects. Update branding, paths, and end-card artwork as needed.