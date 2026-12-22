# Prerequisites

Everything you need before running the split/Shorts scripts.

## 1. Python 3

macOS includes Python 3. Check:

```bash
python3 --version
```

No extra Python packages are required. The scripts use only the standard library (`os`, `re`, `math`, `subprocess`, and sometimes `shutil`).

## 2. FFmpeg

FFmpeg does the actual video cutting, scaling, encoding, and overlays.

### Recommended install (this project)

1. Download or build an `ffmpeg` binary for macOS.
2. Place it at:

   ```text
   ~/bin/ffmpeg
   ```

3. Make it executable:

   ```bash
   chmod +x ~/bin/ffmpeg
   ```

4. Confirm:

   ```bash
   which ffmpeg
   ffmpeg -version
   ```

   Expected `which` output example:

   ```text
   /Users/balajij_othimani/bin/ffmpeg
   ```

5. Add `~/bin` to your shell `PATH` if `which ffmpeg` returns nothing:

   ```bash
   echo 'export PATH="$HOME/bin:$PATH"' >> ~/.zshrc
   source ~/.zshrc
   ```

### Alternative: Homebrew

```bash
brew install ffmpeg
```

Scripts `split_video.py` and `split_video_shorts.py` also look for Homebrew paths (`/opt/homebrew/bin/ffmpeg`, `/usr/local/bin/ffmpeg`) and anything on `PATH` via `which ffmpeg`.

Scripts `split_video_shorts_parts.py` and `split_video_shorts_parts_with_end_card.py` use **`~/bin/ffmpeg` only** (see `FFMPEG` at the top of those files). If you use Homebrew exclusively, either symlink:

```bash
mkdir -p ~/bin
ln -sf "$(which ffmpeg)" ~/bin/ffmpeg
```

or change the `FFMPEG` variable in the script to your binary path.

### FFmpeg features used

| Feature | Used for |
|---------|----------|
| `libx264` | H.264 video encoding |
| AAC | Audio encoding |
| `scale` / `crop` | 9:16 vertical framing (Shorts scripts); end card scaled to match output size |
| `drawtext` | “Part N” labels (needs font support) |
| `filter_complex` / `concat` | Appending the end-card segment |

### Font for part labels

`drawtext` uses **Arial**. On macOS, Arial is usually available to FFmpeg. If labels fail to render, install FFmpeg from a build that includes FreeType/fontconfig, or change `font='Arial'` in the script to a font FFmpeg can resolve on your system.

## 3. Input video

- Common formats: **MP4**, MOV, MKV (whatever your FFmpeg build supports).
- For **Shorts** (`split_video_shorts_parts_with_end_card.py`), landscape source is typical; the script scales and center-crops to **1080×1920**.
- For **landscape** (`split_video_parts_with_end_card.py`), any common HD resolution works; output keeps the source dimensions.
- **Audio is optional**; both end-card scripts detect audio and build the final file accordingly.

## 4. End card PNG (end-card scripts)

For `split_video_parts_with_end_card.py` and `split_video_shorts_parts_with_end_card.py`:

- File name: `kailasha_shorts_end_card.png` (bundled next to the scripts).
- The **Shorts** script scales the image to **1080×1920**; the **landscape** script scales to your video’s detected width×height (e.g. 1920×1080).
- A tall 9:16 PNG still works for landscape (it will be scaled to fit the frame); for best results you can use a landscape end-card asset later.
- Use PNG with transparency if you want it over black; opaque PNG is fine.

## 5. Disk space and time

- Re-encoding uses **much more CPU time** than `split_video.py` (stream copy).
- Each part creates a temporary file during processing, then deletes it.
- Plan roughly **hundreds of MB per Short** depending on source length and quality (`CRF 20` in the main script).

## 6. Folder layout (suggested)

```text
your-project/
  input/
    sample.mp4          # your long video
  output/               # created automatically; Shorts written here
```

Point `INPUT_FILE` and `OUTPUT_FOLDER` in the script to your paths (defaults in the repo point at `Kailasha/Projects/...` — change them for your machine).

## Troubleshooting

| Problem | What to try |
|---------|-------------|
| `FFmpeg not found` / `FFmpeg not found at: ~/bin/ffmpeg` | Install to `~/bin`, add to `PATH`, use Homebrew, or edit `FFMPEG` / `find_ffmpeg` in the script. |
| `Input video not found` | Fix `INPUT_FILE` path; use absolute paths. |
| `End-card image not found` | Keep `kailasha_shorts_end_card.png` beside the script or set `END_CARD_IMAGE`. |
| `Could not read video duration` | Corrupt or unsupported file; try `ffmpeg -i your.mp4` manually. |
| `drawtext` / font errors | Change font name or use an FFmpeg build with drawtext enabled. |
| Clips too long for YouTube Shorts | Use `split_video_shorts_parts_with_end_card.py` (3:00 target) or lower `CHUNK_DURATION`. |