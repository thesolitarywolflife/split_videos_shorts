
import os
import re
import math
import subprocess

from load_video_config import (
    ensure_file_exists,
    load_video_config,
    part_filename,
    part_label,
    require_ffmpeg,
)

# -----------------------------
# SETTINGS (from video_settings.ini)
# -----------------------------

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_CFG = load_video_config(_SCRIPT_DIR)

INPUT_FILE = _CFG["input_file"]
OUTPUT_FOLDER = _CFG["output_folder"]
OUTPUT_PREFIX = _CFG["output_filename_prefix"]

CHUNK_DURATION = _CFG["chunk_duration"]
LABEL_DURATION = _CFG["label_duration"]
END_CARD_DURATION = _CFG["end_card_duration"]
END_CARD_IMAGE = _CFG["end_card_image"]

FFMPEG = require_ffmpeg()

print(f"Using config: {_CFG['config_path']}")

# -----------------------------
# CHECK FILES
# -----------------------------

ensure_file_exists(INPUT_FILE, "Input video", _CFG["config_path"])
ensure_file_exists(
    END_CARD_IMAGE,
    "End-card image",
    _CFG["config_path"],
    ini_key="end_card_image",
)

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# -----------------------------
# GET VIDEO DURATION & SIZE
# -----------------------------

print("Reading video metadata...")
print(f"Using FFmpeg: {FFMPEG}")

probe = subprocess.run(
    [FFMPEG, "-i", INPUT_FILE],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
)

stderr = probe.stderr

duration_match = re.search(
    r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)",
    stderr,
)
if not duration_match:
    raise RuntimeError(
        "Could not read video duration from FFmpeg. "
        "Please check that the input video is valid."
    )

hours = int(duration_match.group(1))
minutes = int(duration_match.group(2))
seconds = float(duration_match.group(3))
total_duration = hours * 3600 + minutes * 60 + seconds

resolution_match = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", stderr)
if resolution_match:
    video_width = int(resolution_match.group(1))
    video_height = int(resolution_match.group(2))
else:
    video_width, video_height = 1920, 1080
    print("Warning: could not detect resolution; using 1920x1080 for end card scaling.")

has_audio = "Audio:" in stderr
total_parts = math.ceil(total_duration / CHUNK_DURATION)

print(f"Video duration: {total_duration:.2f} seconds")
print(f"Resolution: {video_width}x{video_height}")
print(f"Total parts: {total_parts}")

# -----------------------------
# PROCESS VIDEO PARTS
# -----------------------------

for part in range(total_parts):
    start_time = part * CHUNK_DURATION
    remaining_duration = total_duration - start_time
    clip_duration = min(CHUNK_DURATION, remaining_duration)

    part_number = part + 1
    label_text = part_label(_CFG, part_number)

    output_file = os.path.join(
        OUTPUT_FOLDER,
        part_filename(OUTPUT_PREFIX, part_number),
    )
    temp_video = os.path.join(
        OUTPUT_FOLDER,
        part_filename(OUTPUT_PREFIX, part_number, temp=True),
    )

    print(f"\nProcessing {label_text}...")
    print(f"Start: {start_time:.2f}s")
    print(f"Duration: {clip_duration:.2f}s")

    # Original aspect ratio; overlay Part label for the first 10 seconds
    video_filter = (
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

    trim_command = [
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
    ]
    if has_audio:
        trim_command += ["-c:a", "aac", "-b:a", "192k"]
    else:
        trim_command.append("-an")
    trim_command += ["-movflags", "+faststart", temp_video]

    subprocess.run(trim_command, check=True)

    total_output_duration = clip_duration + END_CARD_DURATION
    end_scale = f"[1:v]scale={video_width}:{video_height},setsar=1,setpts=PTS-STARTPTS[v1];"

    if has_audio:
        final_command = [
            FFMPEG, "-y",
            "-i", temp_video,
            "-loop", "1", "-framerate", "30",
            "-t", str(END_CARD_DURATION),
            "-i", END_CARD_IMAGE,
            "-filter_complex",
            "[0:v]setpts=PTS-STARTPTS[v0];"
            f"{end_scale}"
            "[v0][v1]concat=n=2:v=1:a=0[v];"
            f"[0:a]apad=pad_dur={END_CARD_DURATION}[a]",
            "-map", "[v]", "-map", "[a]",
            "-t", str(total_output_duration),
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart",
            output_file,
        ]
    else:
        final_command = [
            FFMPEG, "-y",
            "-i", temp_video,
            "-loop", "1", "-framerate", "30",
            "-t", str(END_CARD_DURATION),
            "-i", END_CARD_IMAGE,
            "-filter_complex",
            "[0:v]setpts=PTS-STARTPTS[v0];"
            f"{end_scale}"
            "[v0][v1]concat=n=2:v=1:a=0[v]",
            "-map", "[v]",
            "-t", str(total_output_duration),
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            output_file,
        ]

    subprocess.run(final_command, check=True)
    os.remove(temp_video)

    print(f"Finished: {output_file}")

print("\n================================")
print("ALL VIDEO PARTS COMPLETED!")
print(f"Output folder: {OUTPUT_FOLDER}")
print("================================")