
import subprocess
import os
import shutil

# Input video
input_file = "/Users/balajij_othimani/Documents/Balaji_Doc/Kailasha/Projects/input/sample.mp4"

# Output folder
output_folder = "/Users/balajij_othimani/Documents/Balaji_Doc/Kailasha/Projects/output"

# Clip duration: 3 minutes
segment_duration = 180

# Find FFmpeg
ffmpeg = shutil.which("ffmpeg")

if not ffmpeg:
    for path in [
        os.path.expanduser("~/bin/ffmpeg"),
        "/opt/homebrew/bin/ffmpeg",
        "/usr/local/bin/ffmpeg",
    ]:
        if os.path.isfile(path):
            ffmpeg = path
            break

if not ffmpeg:
    print("FFmpeg not found!")
    exit(1)

if not os.path.isfile(input_file):
    print("Input video not found!")
    exit(1)

os.makedirs(output_folder, exist_ok=True)

# Convert landscape video to vertical 9:16
video_filter = (
    "scale=1080:1920:force_original_aspect_ratio=increase,"
    "crop=1080:1920"
)

command = [
    ffmpeg,
    "-i", input_file,

    "-map", "0:v:0",
    "-map", "0:a?",

    "-vf", video_filter,

    "-c:v", "libx264",
    "-preset", "medium",
    "-crf", "18",

    "-c:a", "aac",
    "-b:a", "192k",

    "-force_key_frames",
    "expr:gte(t,n_forced*180)",

    "-f", "segment",
    "-segment_time", str(segment_duration),
    "-reset_timestamps", "1",

    os.path.join(output_folder, "Short_%03d.mp4")
]

print("Converting video to vertical 9:16 Shorts...")
print("Splitting into 3-minute clips...")

subprocess.run(command, check=True)

print("All vertical Shorts created successfully!")
print("Output folder:", output_folder)
