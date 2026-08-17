#!/usr/bin/env python3
"""Build offline Lesson 30–31 playlists from the web app's existing MP3s.

Each item follows the app preset: Cedar Mandarin twice, with a 1.25-second
pause after each Mandarin play, then Marin English once.
"""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "offline_audio" / "lessons-30-31-separated"
SAMPLE_RATE = 24_000
PAUSE_FRAMES = 52  # 52 MPEG-2 Layer III frames × 576 samples = 1.248 seconds.


@dataclass(frozen=True)
class Section:
    output_name: str
    directory: str
    id_letter: str
    count: int


SECTIONS = (
    Section("words", "vocabulary", "v", 25),
    Section("sentences", "sentences", "s", 60),
    Section("story", "stories", "t", 20),
    Section("dialogue", "dialogues", "d", 20),
)


def make_silence_mp3() -> bytes:
    """Repeat a known silent frame from the course audio for a 1.248s pause."""
    donor = ROOT / "site/audio/cedar/lesson-30/dialogues/l30d02.mp3"
    data = donor.read_bytes()
    frame_size = 384  # 72 × 128 kbps / 24 kHz, no padding.
    frame = data[:frame_size]
    if frame[:3] != b"\xff\xf3\xc4" or b"LAME3.100" not in frame:
        raise RuntimeError(f"Expected silent donor frame not found in {donor}")
    return frame * PAUSE_FRAMES


def source_path(lesson: int, section: Section, index: int, english: bool) -> Path:
    voice_root = "site/audio/english/marin" if english else "site/audio/cedar"
    item_id = f"l{lesson}{section.id_letter}{index:02d}.mp3"
    return ROOT / voice_root / f"lesson-{lesson}" / section.directory / item_id


def validate_source(path: Path) -> bytes:
    if not path.is_file():
        raise FileNotFoundError(f"Missing source audio: {path}")
    data = path.read_bytes()
    if len(data) < 4 or data[:3] != b"\xff\xf3\xc4":
        raise RuntimeError(f"Unexpected MP3 format: {path}")
    return data


def build_section(lesson: int, section: Section, silence: bytes) -> Path:
    lesson_directory = OUTPUT_DIR / f"lesson-{lesson}"
    lesson_directory.mkdir(parents=True, exist_ok=True)
    output_path = lesson_directory / (
        f"lesson-{lesson}-{section.output_name}-cedar-2x-english-1x.mp3"
    )
    item_count = 0
    with output_path.open("wb") as output:
        for index in range(1, section.count + 1):
            mandarin = validate_source(source_path(lesson, section, index, False))
            english = validate_source(source_path(lesson, section, index, True))
            output.write(mandarin)
            output.write(silence)
            output.write(mandarin)
            output.write(silence)
            output.write(english)
            item_count += 1

    result = subprocess.run(
        ["/usr/bin/afinfo", str(output_path)],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    duration_line = next(
        line.strip() for line in result.splitlines() if "estimated duration:" in line
    )
    print(f"Wrote {output_path} ({item_count} items; {duration_line})")
    return output_path


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    silence = make_silence_mp3()
    outputs = [
        build_section(lesson, section, silence)
        for lesson in (30, 31)
        for section in SECTIONS
    ]

    archive = ROOT / "offline_audio" / "lessons-30-31-separated-mp3.zip"
    if archive.exists():
        archive.unlink()
    shutil.make_archive(str(archive.with_suffix("")), "zip", OUTPUT_DIR)
    print(f"Wrote {archive} ({len(outputs)} files)")


if __name__ == "__main__":
    main()
