from __future__ import annotations

import argparse
import json
import os
import socket
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
PREVIEW_DATA = ROOT / "outputs" / "preview" / "preview_data.json"
SITE_DIR = ROOT / "site"
SITE_DATA_DIR = SITE_DIR / "data"
SITE_AUDIO_DIR = SITE_DIR / "audio"

DEFAULT_TTS_MODEL = "gpt-4o-mini-tts"
DEFAULT_AUDIO_FORMAT = "mp3"
DEFAULT_VOICE = "marin"
PRODUCTION_VOICES = ("marin", "cedar", "nova")
ENGLISH_VOICE = "marin"
DEFAULT_AUDITION_VOICES = ("marin", "cedar", "coral", "nova")
VOICE_LAB_SAMPLE_IDS = ("L01S01", "L01S03")


def _load_env() -> None:
    for filename in (".env", ".env.local"):
        path = ROOT / filename
        if not path.exists():
            continue
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip("'\"")
            os.environ.setdefault(key, value)


def _load_payload() -> dict[str, Any]:
    if not PREVIEW_DATA.exists():
        raise FileNotFoundError(
            f"Missing {PREVIEW_DATA}. Run `PYTHONPATH=src python3 -m mandarin_workbook.cli preview` first."
        )
    return json.loads(PREVIEW_DATA.read_text(encoding="utf-8"))


def _tts_modes(payload: dict[str, Any]) -> dict[str, str]:
    return {mode["mode"]: mode["instruction"] for mode in payload["tts_modes"]}


def _audio_relative_path(lesson: int, section: str, item_id: str, *, voice: str | None = None) -> str:
    suffix = f"-{voice}" if voice else ""
    return f"audio/lesson-{lesson:02d}/{section}/{item_id}{suffix}.{DEFAULT_AUDIO_FORMAT}"


def _voice_audio_relative_path(voice: str, lesson: int, section: str, item_id: str) -> str:
    return f"audio/{voice}/lesson-{lesson:02d}/{section}/{item_id}.{DEFAULT_AUDIO_FORMAT}"


def _english_audio_relative_path(lesson: int, section: str, item_id: str) -> str:
    return f"audio/english/{ENGLISH_VOICE}/lesson-{lesson:02d}/{section}/{item_id}.{DEFAULT_AUDIO_FORMAT}"


def _slug(value: str) -> str:
    return "".join(character if character.isalnum() else "-" for character in value.lower()).strip("-")


def _site_line(line: dict[str, Any], lesson: int, section: str, index: int) -> dict[str, Any]:
    audio_id = line["id"].lower()
    return {
        "index": index,
        "id": line["id"],
        "chinese": line["chinese"],
        "pinyin": line["pinyin"],
        "pronunciationGuide": line["pronunciation_guide"],
        "literalEnglish": line["literal_english"],
        "naturalEnglish": line["natural_english"],
        "grammarNote": line.get("grammar_note", ""),
        "communicativeFunction": line.get("communicative_function", ""),
        "speaker": line.get("speaker"),
        "audio": _voice_audio_relative_path(DEFAULT_VOICE, lesson, section, audio_id),
        "audioByVoice": {
            voice: _voice_audio_relative_path(voice, lesson, section, audio_id)
            for voice in PRODUCTION_VOICES
        },
        "englishAudio": _english_audio_relative_path(lesson, section, audio_id),
    }


def build_site_data(payload: dict[str, Any] | None = None, *, lessons: set[int] | None = None) -> dict[str, Any]:
    payload = payload or _load_payload()
    lessons = lessons or {1, 2, 3}
    SITE_DATA_DIR.mkdir(parents=True, exist_ok=True)
    lesson_rows = []
    for lesson in payload["lessons"]:
        lesson_number = lesson["number"]
        if lesson_number not in lessons:
            continue
        lesson_rows.append(
            {
                "number": lesson_number,
                "title": lesson["title"],
                "communicativeGoal": lesson["communicative_goal"],
                "vocabularyFocus": lesson["vocabulary_focus"],
                "grammarFocus": lesson["grammar_focus"],
                "pronunciationFocus": lesson["pronunciation_focus"],
                "sections": {
                    "words": [
                        {
                            "index": index,
                            "id": item["id"],
                            "chinese": item["chinese"],
                            "pinyin": item["pinyin"],
                            "pronunciationGuide": item["pronunciation_guide"],
                            "literalEnglish": item["literal_english"],
                            "naturalEnglish": item["natural_english"],
                            "notes": item["notes"],
                            "communicativeFunction": item["communicative_function"],
                            "audio": _voice_audio_relative_path(
                                DEFAULT_VOICE, lesson_number, "vocabulary", item["id"].lower()
                            ),
                            "audioByVoice": {
                                voice: _voice_audio_relative_path(
                                    voice, lesson_number, "vocabulary", item["id"].lower()
                                )
                                for voice in PRODUCTION_VOICES
                            },
                            "englishAudio": _english_audio_relative_path(
                                lesson_number, "vocabulary", item["id"].lower()
                            ),
                        }
                        for index, item in enumerate(lesson["vocabulary"], start=1)
                    ],
                    "sentences": [
                        _site_line(line, lesson_number, "sentences", index)
                        for index, line in enumerate(lesson["sentences"], start=1)
                    ],
                    "stories": [
                        _site_line(line, lesson_number, "stories", index)
                        for index, line in enumerate((lesson.get("story") or {}).get("lines", ()), start=1)
                    ],
                    "dialogues": [
                        _site_line(line, lesson_number, "dialogues", index)
                        for index, line in enumerate(lesson.get("dialogue", ()), start=1)
                    ],
                },
            }
        )
    generated_lessons = [lesson["number"] for lesson in lesson_rows]
    if not generated_lessons:
        requested = ", ".join(str(number) for number in sorted(lessons))
        raise RuntimeError(f"No generated lesson data found for requested lessons: {requested}.")
    site_payload = {
        "metadata": {
            **payload["metadata"],
            "scope": f"manual-review Lessons {min(generated_lessons)}–{max(generated_lessons)}",
            "generated_lessons": generated_lessons,
            "review_gate": f"STOP_AFTER_LESSON_{max(generated_lessons)}",
            "production_voices": list(PRODUCTION_VOICES),
            "english_voice": ENGLISH_VOICE,
        },
        "lessons": lesson_rows,
        "voiceLab": build_voice_lab_data(payload),
    }
    (SITE_DATA_DIR / "course.json").write_text(
        json.dumps(site_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return site_payload


def build_voice_lab_data(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    payload = payload or _load_payload()
    modes = payload["tts_modes"]
    lesson_one = next(lesson for lesson in payload["lessons"] if lesson["number"] == 1)
    sample_lines = [line for line in lesson_one["sentences"] if line["id"] in VOICE_LAB_SAMPLE_IDS]
    samples = []
    for line in sample_lines:
        variants = []
        for mode in modes:
            mode_name = mode["mode"]
            for voice in DEFAULT_AUDITION_VOICES:
                variants.append(
                    {
                        "voice": voice,
                        "mode": mode_name,
                        "purpose": mode["purpose"],
                        "instruction": mode["instruction"],
                        "audio": _audio_relative_path(
                            1,
                            "voice-lab",
                            f"{line['id'].lower()}-{_slug(mode_name)}",
                            voice=voice,
                        ),
                    }
                )
        samples.append(
            {
                "id": line["id"],
                "chinese": line["chinese"],
                "pinyin": line["pinyin"],
                "naturalEnglish": line["natural_english"],
                "variants": variants,
            }
        )
    return {
        "lesson": 1,
        "voices": list(DEFAULT_AUDITION_VOICES),
        "modes": modes,
        "samples": samples,
    }


def export_site_data(args: argparse.Namespace) -> None:
    lesson_numbers = set(args.lessons or [1, 2, 3])
    site_payload = build_site_data(lessons=lesson_numbers)
    generated = ", ".join(str(number) for number in site_payload["metadata"]["generated_lessons"])
    print(f"Exported site/data/course.json for lessons {generated}.")


def _speech_request(*, api_key: str, model: str, voice: str, instructions: str, text: str) -> bytes:
    body = json.dumps(
        {
            "model": model,
            "voice": voice,
            "input": text,
            "instructions": instructions,
            "response_format": DEFAULT_AUDIO_FORMAT,
        },
        ensure_ascii=False,
    ).encode("utf-8")
    request = urllib.request.Request(
        "https://api.openai.com/v1/audio/speech",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            retryable = error.code in {408, 409, 429, 500, 502, 503, 504}
            if not retryable or attempt == 2:
                detail = error.read().decode("utf-8", errors="replace")
                raise RuntimeError(f"OpenAI TTS request failed with HTTP {error.code}: {detail}") from error
        except (TimeoutError, socket.timeout, urllib.error.URLError):
            if attempt == 2:
                raise
        time.sleep(2**attempt)
    raise RuntimeError("OpenAI TTS request failed after retries.")


def _write_audio(
    *,
    api_key: str,
    model: str,
    voice: str,
    instructions: str,
    text: str,
    output_path: Path,
    force: bool,
) -> bool:
    if output_path.exists() and not force:
        return False
    output_path.parent.mkdir(parents=True, exist_ok=True)
    audio = _speech_request(api_key=api_key, model=model, voice=voice, instructions=instructions, text=text)
    tmp_path = output_path.with_suffix(f".tmp.{DEFAULT_AUDIO_FORMAT}")
    tmp_path.write_bytes(audio)
    tmp_path.replace(output_path)
    return True


def _append_line_audio_tasks(
    tasks: list[dict[str, str | int]],
    line: dict[str, Any],
    *,
    lesson_number: int,
    section: str,
    instructions: str,
    voices: tuple[str, ...],
    include_english: bool,
) -> None:
    line_id = line["id"].lower()
    for voice in voices:
        tasks.append(
            {
                "lesson": lesson_number,
                "section": section,
                "id": line_id,
                "text": line["chinese"],
                "instructions": instructions,
                "voice": voice,
                "language": "mandarin",
                "path": _voice_audio_relative_path(voice, lesson_number, section, line_id),
            }
        )
    if include_english:
        tasks.append(
            {
                "lesson": lesson_number,
                "section": section,
                "id": line_id,
                "text": line["natural_english"],
                "instructions": "Say this English translation naturally and briefly. Use a warm, clear voice. Do not add extra words.",
                "voice": ENGLISH_VOICE,
                "language": "english",
                "path": _english_audio_relative_path(lesson_number, section, line_id),
            }
        )


def _audio_tasks(
    payload: dict[str, Any],
    *,
    lessons: set[int],
    sections: set[str] | None = None,
    voices: tuple[str, ...] | list[str] | None = None,
    include_english: bool = False,
) -> list[dict[str, str | int]]:
    modes = _tts_modes(payload)
    sections = sections or {"vocabulary", "sentences", "stories", "dialogues"}
    voices = tuple(voices or (os.environ.get("OPENAI_TTS_NARRATOR_VOICE", DEFAULT_VOICE),))
    tasks: list[dict[str, str | int]] = []
    for lesson in payload["lessons"]:
        lesson_number = lesson["number"]
        if lesson_number not in lessons:
            continue
        if "vocabulary" in sections:
            for item in lesson["vocabulary"]:
                for voice in voices:
                    tasks.append(
                        {
                            "lesson": lesson_number,
                            "section": "vocabulary",
                            "id": item["id"].lower(),
                            "text": item["chinese"],
                            "instructions": modes["vocabulary_audio"],
                            "voice": voice,
                            "language": "mandarin",
                            "path": _voice_audio_relative_path(voice, lesson_number, "vocabulary", item["id"].lower()),
                        }
                    )
                if include_english:
                    tasks.append(
                        {
                            "lesson": lesson_number,
                            "section": "vocabulary",
                            "id": item["id"].lower(),
                            "text": item["natural_english"],
                            "instructions": "Say this English meaning naturally and briefly. Use a warm, clear voice. Do not add extra words.",
                            "voice": ENGLISH_VOICE,
                            "language": "english",
                            "path": _english_audio_relative_path(lesson_number, "vocabulary", item["id"].lower()),
                        }
                    )
        if "sentences" in sections:
            for line in lesson["sentences"]:
                _append_line_audio_tasks(
                    tasks,
                    line,
                    lesson_number=lesson_number,
                    section="sentences",
                    instructions=modes["sentence_audio"],
                    voices=voices,
                    include_english=include_english,
                )
        if "stories" in sections and lesson.get("story"):
            for line in lesson["story"]["lines"]:
                _append_line_audio_tasks(
                    tasks,
                    line,
                    lesson_number=lesson_number,
                    section="stories",
                    instructions=modes["story_narrator"],
                    voices=voices,
                    include_english=include_english,
                )
        if "dialogues" in sections:
            for line in lesson.get("dialogue", ()):
                _append_line_audio_tasks(
                    tasks,
                    line,
                    lesson_number=lesson_number,
                    section="dialogues",
                    instructions=modes["dialogue_two_speaker"],
                    voices=voices,
                    include_english=include_english,
                )
    return tasks


def generate_lesson_audio(args: argparse.Namespace) -> None:
    _load_env()
    payload = _load_payload()
    lesson_numbers = set(args.lessons or [1, 2, 3])
    build_site_data(payload, lessons=lesson_numbers)
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set in the environment, .env, or .env.local.")
    model = os.environ.get("OPENAI_TTS_MODEL", DEFAULT_TTS_MODEL)
    sections = set(args.sections or ["vocabulary", "sentences", "stories", "dialogues"])
    voices = tuple(args.voices or PRODUCTION_VOICES)
    tasks = _audio_tasks(
        payload,
        lessons=lesson_numbers,
        sections=sections,
        voices=voices,
        include_english=args.english,
    )
    if args.limit:
        tasks = tasks[: args.limit]
    created = 0
    skipped = 0
    for index, task in enumerate(tasks, start=1):
        relative = str(task["path"])
        output_path = SITE_DIR / relative
        wrote = _write_audio(
            api_key=api_key,
            model=model,
            voice=str(task["voice"]),
            instructions=str(task["instructions"]),
            text=str(task["text"]),
            output_path=output_path,
            force=args.force,
        )
        if wrote:
            created += 1
            print(f"[{index}/{len(tasks)}] wrote {relative}", flush=True)
        else:
            skipped += 1
            print(f"[{index}/{len(tasks)}] kept {relative}", flush=True)
    print(f"Audio complete: {created} written, {skipped} skipped.", flush=True)


def generate_auditions(args: argparse.Namespace) -> None:
    _load_env()
    payload = _load_payload()
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set in the environment, .env, or .env.local.")
    model = os.environ.get("OPENAI_TTS_MODEL", DEFAULT_TTS_MODEL)
    modes = _tts_modes(payload)
    sample_texts = [
        payload["lessons"][0]["vocabulary"][0]["chinese"],
        payload["lessons"][0]["sentences"][0]["chinese"],
        payload["lessons"][1]["sentences"][8]["chinese"],
        payload["lessons"][2]["sentences"][15]["chinese"],
    ]
    voices = tuple(args.voices or DEFAULT_AUDITION_VOICES)
    for voice in voices:
        combined_text = "\n".join(sample_texts)
        relative = _audio_relative_path(0, "auditions", "mandarin-sample", voice=voice)
        output_path = SITE_DIR / relative
        wrote = _write_audio(
            api_key=api_key,
            model=model,
            voice=voice,
            instructions=modes["sentence_audio"],
            text=combined_text,
            output_path=output_path,
            force=args.force,
        )
        status = "wrote" if wrote else "kept"
        print(f"{status} {relative}")


def generate_voice_lab(args: argparse.Namespace) -> None:
    _load_env()
    payload = _load_payload()
    build_site_data(payload, lessons={1, 2, 3})
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set in the environment, .env, or .env.local.")
    model = os.environ.get("OPENAI_TTS_MODEL", DEFAULT_TTS_MODEL)
    lab = build_voice_lab_data(payload)
    tasks = []
    for sample in lab["samples"]:
        for variant in sample["variants"]:
            tasks.append(
                {
                    "text": sample["chinese"],
                    "voice": variant["voice"],
                    "instructions": variant["instruction"],
                    "audio": variant["audio"],
                }
            )
    if args.limit:
        tasks = tasks[: args.limit]
    created = 0
    skipped = 0
    for index, task in enumerate(tasks, start=1):
        output_path = SITE_DIR / task["audio"]
        wrote = _write_audio(
            api_key=api_key,
            model=model,
            voice=task["voice"],
            instructions=task["instructions"],
            text=task["text"],
            output_path=output_path,
            force=args.force,
        )
        if wrote:
            created += 1
            print(f"[{index}/{len(tasks)}] wrote {task['audio']}", flush=True)
        else:
            skipped += 1
            print(f"[{index}/{len(tasks)}] kept {task['audio']}", flush=True)
    print(f"Voice lab complete: {created} written, {skipped} skipped.", flush=True)


def add_audio_subcommands(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    site_data = subparsers.add_parser("site-data", help="Export static JSON data for the GitHub Pages player")
    site_data.add_argument("--lessons", nargs="+", type=int, help="Lesson numbers to export; defaults to 1 2 3")
    site_data.set_defaults(handler=export_site_data)

    audio = subparsers.add_parser("audio", help="Generate OpenAI TTS audio for generated preview lessons")
    audio.add_argument("--lessons", nargs="+", type=int, help="Lesson numbers to generate; defaults to generated preview lessons")
    audio.add_argument(
        "--sections",
        nargs="+",
        choices=("vocabulary", "sentences", "stories", "dialogues"),
        help="Sections to generate; defaults to all course sections",
    )
    audio.add_argument("--voices", nargs="+", help="Mandarin voices to generate; defaults to marin cedar nova")
    audio.add_argument("--english", action="store_true", help="Also generate English translation clips with the English voice")
    audio.add_argument("--limit", type=int, help="Generate only the first N clips for testing")
    audio.add_argument("--force", action="store_true", help="Regenerate audio files that already exist")
    audio.set_defaults(handler=generate_lesson_audio)

    audition = subparsers.add_parser("audition-voices", help="Generate a small Mandarin voice audition set")
    audition.add_argument("--voices", nargs="+", help="Voice names to audition")
    audition.add_argument("--force", action="store_true", help="Regenerate audition files that already exist")
    audition.set_defaults(handler=generate_auditions)

    voice_lab = subparsers.add_parser("voice-lab", help="Generate Lesson 1 voice/prompt comparison audio")
    voice_lab.add_argument("--limit", type=int, help="Generate only the first N lab clips for testing")
    voice_lab.add_argument("--force", action="store_true", help="Regenerate lab audio files that already exist")
    voice_lab.set_defaults(handler=generate_voice_lab)
