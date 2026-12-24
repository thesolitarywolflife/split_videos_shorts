#!/usr/bin/env python3
"""Run a split script using video_settings.ini (no editing Python files)."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

SCRIPTS = {
    "shorts-end-card": "split_video_shorts_parts_with_end_card.py",
    "landscape-end-card": "split_video_parts_with_end_card.py",
    "shorts-parts": "split_video_shorts_parts.py",
    "shorts": "split_video_shorts.py",
    "split": "split_video.py",
}

ALIAS = {
    "1": "shorts-end-card",
    "2": "landscape-end-card",
    "3": "shorts-parts",
    "4": "shorts",
    "5": "split",
}


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run a video tool; settings come from video_settings.ini.",
    )
    parser.add_argument(
        "job",
        nargs="?",
        choices=list(SCRIPTS.keys()) + list(ALIAS.keys()),
        help="Which script to run",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List available jobs and exit",
    )
    args = parser.parse_args()
    root = Path(__file__).resolve().parent

    if args.list or not args.job:
        print("Jobs (edit video_settings.ini first):\n")
        for key, script in SCRIPTS.items():
            print(f"  {key:20}  {script}")
        print("\nExample:")
        print(f"  python3 {Path(__file__).name} shorts-end-card")
        return 0 if args.list else 1

    job = ALIAS.get(args.job, args.job)
    script = root / SCRIPTS[job]
    if not script.is_file():
        print(f"Missing script: {script}", file=sys.stderr)
        return 1

    print(f"Running {script.name} (config: video_settings.ini)\n")
    return subprocess.call([sys.executable, str(script)], cwd=str(root))


if __name__ == "__main__":
    sys.exit(main())