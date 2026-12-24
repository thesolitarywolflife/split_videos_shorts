#!/usr/bin/env python3
"""
Rename video files in a folder using a starting name and incrementing the number.

Example:
  python3 rename_videos_increment.py /path/to/folder shorts_part_26.mp4

  If the folder has 10 videos (sorted by name), they become:
    shorts_part_26.mp4, shorts_part_27.mp4, ... shorts_part_35.mp4
"""

from __future__ import annotations

import argparse
import re
import sys
import uuid
from pathlib import Path

VIDEO_EXTENSIONS = {
    ".mp4", ".mov", ".mkv", ".avi", ".m4v", ".webm", ".flv", ".wmv", ".mpeg", ".mpg",
}

# last run of digits before the file extension, e.g. shorts_part_26.mp4 -> 26
NAME_PATTERN = re.compile(r"^(?P<prefix>.*?)(?P<number>\d+)(?P<suffix>\.[^.]+)$")


def parse_target_name(name: str) -> tuple[str, int, str]:
    match = NAME_PATTERN.match(name)
    if not match:
        raise ValueError(
            f"Target name must contain a number before the extension, e.g. shorts_part_26.mp4 "
            f"(got: {name!r})"
        )
    prefix = match.group("prefix")
    number = int(match.group("number"))
    suffix = match.group("suffix")
    return prefix, number, suffix


def list_videos(folder: Path, extensions: set[str]) -> list[Path]:
    files = [
        p
        for p in folder.iterdir()
        if p.is_file() and p.suffix.lower() in extensions
    ]
    return sorted(files, key=lambda p: p.name.lower())


def build_renames(
    files: list[Path], prefix: str, start_number: int, suffix: str
) -> list[tuple[Path, Path]]:
    plans: list[tuple[Path, Path]] = []
    num = start_number
    for path in files:
        new_name = f"{prefix}{num}{suffix}"
        plans.append((path, path.parent / new_name))
        num += 1
    return plans


def validate_plans(plans: list[tuple[Path, Path]]) -> None:
    targets = [dst for _, dst in plans]
    if len(targets) != len(set(targets)):
        raise RuntimeError("Internal error: duplicate target names.")

    sources = {src.resolve() for src, _ in plans}
    for src, dst in plans:
        if dst.exists() and dst.resolve() not in sources:
            raise FileExistsError(
                f"Target already exists and is not being renamed from this batch: {dst.name}"
            )


def apply_renames(plans: list[tuple[Path, Path]]) -> None:
    """Rename via temporary names so we never clobber an existing file."""
    temp_pairs: list[tuple[Path, Path]] = []
    token = uuid.uuid4().hex[:12]

    for i, (src, _dst) in enumerate(plans):
        temp = src.parent / f".rename_tmp_{token}_{i}{src.suffix}"
        src.rename(temp)
        temp_pairs.append((temp, _dst))

    for temp, dst in temp_pairs:
        temp.rename(dst)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Rename videos in a folder with an incrementing number in the filename.",
    )
    parser.add_argument(
        "folder",
        type=Path,
        help="Folder containing video files",
    )
    parser.add_argument(
        "target_name",
        help="Desired name for the first file, e.g. shorts_part_26.mp4",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show planned renames without changing files",
    )
    parser.add_argument(
        "--all-files",
        action="store_true",
        help="Include every file in the folder, not only common video extensions",
    )
    args = parser.parse_args()

    folder = args.folder.expanduser().resolve()
    if not folder.is_dir():
        print(f"Not a folder: {folder}", file=sys.stderr)
        return 1

    try:
        prefix, start_number, suffix = parse_target_name(args.target_name)
    except ValueError as e:
        print(e, file=sys.stderr)
        return 1

    extensions = set() if args.all_files else VIDEO_EXTENSIONS
    files = list_videos(folder, extensions) if extensions else sorted(
        [p for p in folder.iterdir() if p.is_file()],
        key=lambda p: p.name.lower(),
    )

    if not files:
        print(f"No files found in {folder}", file=sys.stderr)
        return 1

    plans = build_renames(files, prefix, start_number, suffix)

    try:
        validate_plans(plans)
    except (FileExistsError, RuntimeError) as e:
        print(e, file=sys.stderr)
        return 1

    print(f"Folder: {folder}")
    print(f"Files to rename: {len(plans)} (sorted A→Z by current name)\n")

    for src, dst in plans:
        print(f"  {src.name}  →  {dst.name}")

    if args.dry_run:
        print("\n(dry-run: no files changed)")
        return 0

    apply_renames(plans)
    print("\nDone.")
    return 0


if __name__ == "__main__":
    sys.exit(main())