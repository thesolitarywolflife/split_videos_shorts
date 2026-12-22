
import os
import re
import math
import subprocess

# -----------------------------
# SETTINGS
# -----------------------------

FFMPEG = os.path.expanduser("~/bin/ffmpeg")

INPUT_FILE = (
    "/Users/balajij_othimani/Documents/Balaji_Doc/"
    "Kailasha/Projects/input/sample.mp4"
)

OUTPUT_FOLDER = (
    "/Users/balajij_othimani/Documents/Balaji_Doc/"
    "Kailasha/Projects/output"
)

CHUNK_DURATION = 180       # 3 minutes per clip
VERTICAL_WIDTH = 1080
VERTICAL_HEIGHT = 1920
LABEL_DURATION = 10        # Show Part label for first 10 seconds

# -----------------------------
# CHECK FILES
# -----------------------------

if not os.path.isfile(FFMPEG):
    raise FileNotFoundError(f"FFmpeg not found at: {FFMPEG}")

if not os.path.isfile(INPUT_FILE):
    raise FileNotFoundError(f"Input video not found: {INPUT_FILE}")

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# -----------------------------
# GET VIDEO DURATION
# No ffprobe required
# -----------------------------

print("Reading video duration...")

result = subprocess.run(
    [FFMPEG, "-i", INPUT_FILE],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)

match = re.search(
    r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)",
    result.stderr
)

if not match:
    raise RuntimeError(
        "Could not read video duration from FFmpeg. "
        "Please check that the input video is valid."
    )

hours = int(match.group(1))
minutes = int(match.group(2))
seconds = float(match.group(3))

total_duration = hours * 3600 + minutes * 60 + seconds

total_parts = math.ceil(total_duration / CHUNK_DURATION)

print(f"Video duration: {total_duration:.2f} seconds")
print(f"Total parts: {total_parts}")

# -----------------------------
# PROCESS VIDEO PARTS
# -----------------------------

for part in range(total_parts):

    start_time = part * CHUNK_DURATION
    remaining_duration = total_duration - start_time
    clip_duration = min(CHUNK_DURATION, remaining_duration)

    part_number = part + 1

    output_file = os.path.join(
        OUTPUT_FOLDER,
        f"Short_Part_{part_number:02d}.mp4"
    )

    label_text = f"Part {part_number}"

    print(f"\nProcessing {label_text}...")
    print(f"Start: {start_time:.2f}s")
    print(f"Duration: {clip_duration:.2f}s")

    # Crop landscape video to fill a 9:16 vertical frame
    # Keep label visible during the first 10 seconds
    video_filter = (
        f"scale={VERTICAL_WIDTH}:{VERTICAL_HEIGHT}:"
        "force_original_aspect_ratio=increase,"
        f"crop={VERTICAL_WIDTH}:{VERTICAL_HEIGHT},"
        "setsar=1,"
        f"drawtext=text='{label_text}':"
        "font='Arial':"
        "fontcolor=white:"
        "fontsize=58:"
        "borderw=3:"
        "bordercolor=black:"
        "box=1:"
        "boxcolor=black@0.45:"
        "boxborderw=18:"
        "x=w-tw-60:"
        "y=h-th-100:"
        f"enable='between(t,0,{LABEL_DURATION})'"
    )

    command = [
        FFMPEG,
        "-y",
        "-ss", str(start_time),
        "-i", INPUT_FILE,
        "-t", str(clip_duration),
        "-vf", video_filter,
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        output_file
    ]

    subprocess.run(command, check=True)

    print(f"Finished: {output_file}")

print("\n================================")
print("ALL VIDEO PARTS COMPLETED!")
print(f"Output folder: {OUTPUT_FOLDER}")
print("================================")
