# How to Use

Step-by-step guide for the Shorts pipeline and the simpler split scripts.

## Configure once: `video_settings.ini`

Edit **`video_settings.ini`** in this folder (do not edit paths inside each `.py` file).

| Section / key | Purpose |
|---------------|---------|
| `[paths]` `input_file` | Full path to source video |
| `[paths]` `output_folder` | Where clips are saved |
| `[paths]` `end_card_image` | PNG for end-card scripts |
| `[names]` `output_filename_prefix` | Files: `shorts_part_01.mp4`, `shorts_part_02.mp4`, … |
| `[names]` `part_label_format` | On-screen text; `{n}` → 1, 2, 3… (default `Part {n}`) |
| `[timing]` | Chunk lengths, end-card seconds (see file comments) |

Run any tool (settings load automatically):

```bash
python3 run_from_config.py --list
python3 run_from_config.py shorts-end-card
```

Or call a script directly:

```bash
python3 split_video_shorts_parts_with_end_card.py
```

Use another config path:

```bash
export VIDEO_SETTINGS=/path/to/my_video_settings.ini
```

Template: copy **`video_settings.example.ini`** to **`video_settings.ini`** on a new machine.

---

## Recommended: Shorts with part labels + end card

**Script:** `split_video_shorts_parts_with_end_card.py`

### What you get

- Source split into chunks of **170 seconds** of main content.
- Each exported file is **180 seconds (3:00)** total: content + **10 seconds** of end-card image.
- **“Part N”** text overlay for the **first 10 seconds** (top area of the frame).
- Vertical **1080×1920** output, filenames like `Short_Part_01.mp4`, `Short_Part_02.mp4`, …

### Step 1 — Configure settings

Open `split_video_shorts_parts_with_end_card.py` and edit the **SETTINGS** block at the top:

| Variable | Meaning |
|----------|---------|
| `FFMPEG` | Path to FFmpeg (default: `~/bin/ffmpeg`) |
| `INPUT_FILE` | Full path to your long source video |
| `OUTPUT_FOLDER` | Folder where Shorts will be saved (created if missing) |
| `CHUNK_DURATION` | Seconds of **content** per part before the end card (default `170`) |
| `END_CARD_DURATION` | Seconds of end card at the end of each file (default `10`) |
| `END_CARD_IMAGE` | Defaults to `kailasha_shorts_end_card.png` in this repo folder |
| `LABEL_DURATION` | Seconds to show “Part N” (default `10`) |
| `VERTICAL_WIDTH` / `VERTICAL_HEIGHT` | Output size (default 1080×1920) |

Example:

```python
INPUT_FILE = "/Users/you/Videos/my_episode.mp4"
OUTPUT_FOLDER = "/Users/you/Videos/shorts_output"
```

### Step 2 — Run

From this project directory:

```bash
cd "/Users/balajij_othimani/Documents/Balaji_Doc/Split_videos_shorts"
python3 split_video_shorts_parts_with_end_card.py
```

Or from anywhere:

```bash
python3 "/path/to/split_video_shorts_parts_with_end_card.py"
```

### Step 3 — Watch the console

The script will:

1. Read duration from FFmpeg (no separate `ffprobe` needed).
2. Print total seconds and number of parts.
3. For each part: extract segment → apply vertical crop/scale and label → append end card → save final MP4.

When finished:

```text
ALL VIDEO PARTS COMPLETED!
Output folder: ...
```

### Step 4 — Upload

Upload each `Short_Part_XX.mp4` to YouTube Shorts (or your platform). Each file is already capped at about three minutes including the promo card.

---

## Landscape clips with part labels + end card

**Script:** `split_video_parts_with_end_card.py`

Use this when you want **regular horizontal video** (not 9:16 Shorts) but still want numbered parts and the promotional end card on every segment — for example full YouTube uploads split into ~3-minute chapters.

### What you get

- **170 seconds** of content + **10 seconds** end card = **3:00** per file.
- **Original resolution and aspect ratio** (e.g. 1920×1080); no vertical crop.
- **“Part N”** overlay for the **first 10 seconds**.
- Filenames: `Clip_Part_01.mp4`, `Clip_Part_02.mp4`, …

### Configure and run

Edit **SETTINGS** at the top of the script:

| Variable | Meaning |
|----------|---------|
| `INPUT_FILE` | Full path to your long source video |
| `OUTPUT_FOLDER` | Where clips are written |
| `CHUNK_DURATION` | Content seconds per part before end card (default `170`) |
| `END_CARD_DURATION` | End-card length in seconds (default `10`) |
| `LABEL_DURATION` | How long “Part N” stays visible (default `10`) |
| `END_CARD_IMAGE` | Defaults to `kailasha_shorts_end_card.png` beside the script |

FFmpeg is auto-detected: `PATH` → `~/bin/ffmpeg` → Homebrew.

```bash
python3 split_video_parts_with_end_card.py
```

Processing is the same two-pass flow as the Shorts end-card script (trim + label → append scaled end card), but the video filter only adds `drawtext` — no `scale`/`crop` to 9:16.

---

## Parts only (no end card)

**Script:** `split_video_shorts_parts.py`

Same part labels and **180-second** chunks (full 3 minutes of content per file, no end card). Configure `INPUT_FILE`, `OUTPUT_FOLDER`, and `CHUNK_DURATION` the same way, then:

```bash
python3 split_video_shorts_parts.py
```

---

## Vertical Shorts without part labels

**Script:** `split_video_shorts.py`

- Single FFmpeg command: segment into **3-minute** vertical clips.
- Output pattern: `Short_000.mp4`, `Short_001.mp4`, …

Edit `input_file` and `output_folder` at the top of the file, then:

```bash
python3 split_video_shorts.py
```

FFmpeg is resolved via `PATH`, then `~/bin/ffmpeg`, then Homebrew paths.

---

## Fast split (no vertical conversion)

**Script:** `split_video.py`

- **Stream copy** — very fast, no re-encode.
- Keeps original resolution and codec.
- **3-minute** segments: `Clip_000.mp4`, `Clip_001.mp4`, …

Edit paths at the top, then:

```bash
python3 split_video.py
```

---

## Choosing a script

```mermaid
flowchart TD
  A[Long source video] --> B{Need 9:16 Shorts?}
  B -->|No| B2{Part labels or end card?}
  B2 -->|Neither| C[split_video.py]
  B2 -->|Labels + end card| I[split_video_parts_with_end_card.py]
  B -->|Yes| D{Part labels?}
  D -->|No| E[split_video_shorts.py]
  D -->|Yes| F{10s promo end card?}
  F -->|No| G[split_video_shorts_parts.py]
  F -->|Yes| H[split_video_shorts_parts_with_end_card.py]
```

---

## Processing flow (end-card scripts)

For each part, internally (`split_video_parts_with_end_card.py` and `split_video_shorts_parts_with_end_card.py`):

1. **Trim** — `-ss` start, `-t` duration from source.
2. **Filter** — draw “Part N” for `t` in 0…10; Shorts script also scale/crop to **1080×1920**.
3. **Encode** — H.264 + AAC (or no audio) to a temporary file.
4. **Concat** — video from temp + looping end-card image scaled to output size; pad audio if present.
5. **Cleanup** — delete `*_temp.mp4`.

---

## Tips

- **Test one part first:** temporarily set a very short source or add a debug limit (you would need a small code change) — or run on a short test clip by pointing `INPUT_FILE` at a 5-minute sample.
- **Quality:** lower `crf` in the script means higher quality and larger files (default `20`).
- **Timing for Shorts:** `CHUNK_DURATION + END_CARD_DURATION` should stay **≤ 180** for a strict 3:00 cap (default 170 + 10 = 180).
- **Paths:** prefer absolute paths on macOS to avoid confusion when running from another directory.

---

## Related doc

Install and environment setup: [PREREQUISITES.md](PREREQUISITES.md)

Project overview: [README.md](README.md)