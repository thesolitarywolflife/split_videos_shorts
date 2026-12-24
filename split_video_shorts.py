
import os
import subprocess

from load_video_config import ensure_file_exists, load_video_config, require_ffmpeg

# -----------------------------
# SETTINGS (from video_settings.ini)
# -----------------------------

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_CFG = load_video_config(_SCRIPT_DIR)

FFMPEG = require_ffmpeg()
INPUT_FILE = _CFG["input_file"]
OUTPUT_FOLDER = _CFG["output_folder"]
OUTPUT_PREFIX = _CFG["output_filename_prefix"]
SEGMENT_DURATION = _CFG["segment_duration"]

VERTICAL_WIDTH = 1080
VERTICAL_HEIGHT = 1920

print(f"Using config: {_CFG['config_path']}")

# -----------------------------
# CHECK FILES
# -----------------------------

ensure_file_exists(INPUT_FILE, "Input video", _CFG["config_path"])
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

video_filter = (
    f"scale={VERTICAL_WIDTH}:{VERTICAL_HEIGHT}:force_original_aspect_ratio=increase,"
    f"crop={VERTICAL_WIDTH}:{VERTICAL_HEIGHT}"
)

segment_pattern = os.path.join(OUTPUT_FOLDER, f"{OUTPUT_PREFIX}_%03d.mp4")

command = [
    FFMPEG,
    "-i", INPUT_FILE,
    "-map", "0:v:0",
    "-map", "0:a?",
    "-vf", video_filter,
    "-c:v", "libx264",
    "-preset", "medium",
    "-crf", "18",
    "-c:a", "aac",
    "-b:a", "192k",
    "-force_key_frames",
    f"expr:gte(t,n_forced*{SEGMENT_DURATION})",
    "-f", "segment",
    "-segment_time", str(SEGMENT_DURATION),
    "-reset_timestamps", "1",
    segment_pattern,
]

print(f"Using FFmpeg: {FFMPEG}")
print("Converting video to vertical 9:16 Shorts...")
print("Splitting into segments...")

subprocess.run(command, check=True)

print("All vertical Shorts created successfully!")
print("Output folder:", OUTPUT_FOLDER)