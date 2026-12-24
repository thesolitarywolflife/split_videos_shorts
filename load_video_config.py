"""Load shared settings from video_settings.ini (stdlib only)."""

from __future__ import annotations

import os
import shutil
from configparser import ConfigParser
from pathlib import Path

CONFIG_FILENAME = "video_settings.ini"
EXAMPLE_FILENAME = "video_settings.example.ini"


def config_file_path(script_dir: str | None = None) -> Path:
    env_path = os.environ.get("VIDEO_SETTINGS")
    if env_path:
        return Path(env_path).expanduser().resolve()
    base = script_dir or os.path.dirname(os.path.abspath(__file__))
    return Path(base) / CONFIG_FILENAME


def _expand(path: str) -> str:
    return os.path.expanduser(path.strip())


def load_video_config(script_dir: str | None = None) -> dict:
    path = config_file_path(script_dir)
    if not path.is_file():
        raise FileNotFoundError(
            f"Config file not found: {path}\n"
            f"Copy {EXAMPLE_FILENAME} to {CONFIG_FILENAME} in the project folder "
            f"and edit your paths."
        )

    parser = ConfigParser()
    parser.read(path, encoding="utf-8")

    if "paths" not in parser:
        raise ValueError(f"{path}: missing [paths] section")

    paths = parser["paths"]
    names = parser["names"] if parser.has_section("names") else {}
    timing = parser["timing"] if parser.has_section("timing") else {}

    required = ("input_file", "output_folder")
    for key in required:
        if key not in paths or not paths[key].strip():
            raise ValueError(f"{path}: [paths] must set {key}")

    cfg = {
        "config_path": str(path),
        "input_file": _expand(paths["input_file"]),
        "output_folder": _expand(paths["output_folder"]),
        "end_card_image": _expand(paths["end_card_image"])
        if paths.get("end_card_image", "").strip()
        else "",
        "output_filename_prefix": names.get(
            "output_filename_prefix", "shorts_part"
        ).strip(),
        "part_label_format": names.get("part_label_format", "Part {n}").strip(),
        "chunk_duration": int(timing.get("chunk_duration", "170")),
        "chunk_duration_no_end_card": int(timing.get("chunk_duration_no_end_card", "180")),
        "end_card_duration": int(timing.get("end_card_duration", "10")),
        "label_duration": int(timing.get("label_duration", "10")),
        "segment_duration": int(timing.get("segment_duration", "180")),
    }
    return cfg


def part_filename(prefix: str, part_number: int, *, temp: bool = False) -> str:
    """e.g. shorts_part + 1 -> shorts_part_01.mp4"""
    stem = f"{prefix}_{part_number:02d}"
    if temp:
        stem += "_temp"
    return f"{stem}.mp4"


def part_label(cfg: dict, part_number: int) -> str:
    fmt = cfg.get("part_label_format", "Part {n}")
    return fmt.replace("{n}", str(part_number))


def ensure_file_exists(
    path: str,
    label: str,
    config_path: str,
    *,
    ini_key: str = "input_file",
) -> None:
    if not os.path.isfile(path):
        raise FileNotFoundError(
            f"{label} not found:\n  {path}\n\n"
            f"Open video_settings.ini and set [paths] {ini_key}:\n  {config_path}"
        )


def find_ffmpeg() -> str | None:
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        return ffmpeg
    for candidate in (
        os.path.expanduser("~/bin/ffmpeg"),
        "/opt/homebrew/bin/ffmpeg",
        "/usr/local/bin/ffmpeg",
    ):
        if os.path.isfile(candidate):
            return candidate
    return None


def require_ffmpeg() -> str:
    """Prefer ~/bin/ffmpeg (project default), then PATH / Homebrew."""
    preferred = os.path.expanduser("~/bin/ffmpeg")
    if os.path.isfile(preferred):
        return preferred
    found = find_ffmpeg()
    if found:
        return found
    raise FileNotFoundError(
        "FFmpeg not found at ~/bin/ffmpeg. Install FFmpeg there, on PATH, or via Homebrew."
    )