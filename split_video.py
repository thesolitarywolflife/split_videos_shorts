
import subprocess
import os
import shutil

# Video file
input_file = "/Users/balajij_othimani/Documents/Balaji_Doc/Kailasha/Projects/input/sample.mp4"

# Output folder
output_folder = "/Users/balajij_othimani/Documents/Balaji_Doc/Kailasha/Projects/output"

# 3 minutes = 180 seconds
segment_duration = 180

# Automatically find FFmpeg
ffmpeg = shutil.which("ffmpeg")

# Check common Mac installation locations
if not ffmpeg:
    for path in [
        os.path.expanduser("~/bin/ffmpeg"),
        "/opt/homebrew/bin/ffmpeg",
        "/usr/local/bin/ffmpeg",
    ]:
        if os.path.isfile(path):
            ffmpeg = path
            break

# Stop if FFmpeg is missing
if not ffmpeg:
    print("FFmpeg not found!")
    print("Install it using: brew install ffmpeg")
    exit(1)

# Check video exists
if not os.path.isfile(input_file):
    print("Video not found:", input_file)
    exit(1)

os.makedirs(output_folder, exist_ok=True)

command = [
    ffmpeg,
    "-i", input_file,
    "-map", "0",
    "-c", "copy",
    "-f", "segment",
    "-segment_time", str(segment_duration),
    "-reset_timestamps", "1",
    os.path.join(output_folder, "Clip_%03d.mp4")
]

print("Using FFmpeg:", ffmpeg)
print("Splitting video into 3-minute clips...")

subprocess.run(command, check=True)

print("All clips created successfully!")
print("Output folder:", output_folder)
