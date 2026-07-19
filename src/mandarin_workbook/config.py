from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class LessonObjective:
    lesson: int
    title: str
    communicative_goal: str
    vocabulary_focus: str
    grammar_focus: str
    dialogue_focus: str
    story_context: str
    pronunciation_focus: str
    notes: str


@dataclass(frozen=True)
class ValidationPolicy:
    banned_chinese_patterns: tuple[str, ...]
    allowed_single_word_conversation_lines: tuple[str, ...]
    allowed_compositional_vocabulary: tuple[str, ...]
    repeated_start_threshold: float = 0.35


def load_lesson_objectives(limit: int = 60) -> tuple[LessonObjective, ...]:
    text = (ROOT / "data" / "lesson_plan.yaml").read_text(encoding="utf-8")
    blocks = re.split(r"(?=^- lesson: \d+$)", text, flags=re.MULTILINE)
    objectives: list[LessonObjective] = []
    for block in blocks:
        match = re.match(r"^- lesson: (\d+)$", block, flags=re.MULTILINE)
        if not match:
            continue
        number = int(match.group(1))
        if number > limit:
            break
        values = {
            key: value.strip().strip("'\"")
            for key, value in re.findall(r"^  ([a-z_]+): (.*)$", block, flags=re.MULTILINE)
        }
        objectives.append(
            LessonObjective(
                lesson=number,
                title=values["title"],
                communicative_goal=values["communicative_goal"],
                vocabulary_focus=values["vocabulary_focus"],
                grammar_focus=values["grammar_focus"],
                dialogue_focus=values["dialogue_focus"],
                story_context=values["story_context"],
                pronunciation_focus=values["pronunciation_focus"],
                notes=values["notes"],
            )
        )
    expected = list(range(1, limit + 1))
    if [objective.lesson for objective in objectives] != expected:
        raise RuntimeError(f"Expected ordered lesson objectives {expected}; configuration is incomplete.")
    return tuple(objectives)


def _yaml_list(text: str, key: str) -> tuple[str, ...]:
    match = re.search(
        rf"^{re.escape(key)}:\n(?P<body>(?:- .*(?:\n|$))+)",
        text,
        flags=re.MULTILINE,
    )
    if not match:
        raise RuntimeError(f"Missing YAML list: {key}")
    return tuple(
        line.removeprefix("- ").strip().strip("'\"")
        for line in match.group("body").splitlines()
        if line.startswith("- ")
    )


def load_validation_policy() -> ValidationPolicy:
    text = (ROOT / "data" / "validation_rules.yaml").read_text(encoding="utf-8")
    return ValidationPolicy(
        banned_chinese_patterns=_yaml_list(text, "banned_chinese_patterns"),
        allowed_single_word_conversation_lines=_yaml_list(text, "allowed_single_word_conversation_lines"),
        allowed_compositional_vocabulary=_yaml_list(text, "allowed_compositional_vocabulary"),
    )


def load_tts_modes() -> tuple[dict[str, str], ...]:
    text = (ROOT / "data" / "tts_prompts.yaml").read_text(encoding="utf-8")
    modes_block = text.split("modes:\n", 1)[1].split("lesson_speed_progression:\n", 1)[0]
    matches = list(re.finditer(r"^  ([a-z_]+):\n", modes_block, flags=re.MULTILINE))
    modes: list[dict[str, str]] = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(modes_block)
        block = modes_block[match.end() : end]
        purpose = re.search(r"^    purpose: (.*)$", block, flags=re.MULTILINE)
        instruction = re.search(
            r"^    instruction: (.*(?:\n      .*)*)$",
            block,
            flags=re.MULTILINE,
        )
        if purpose and instruction:
            modes.append(
                {
                    "mode": match.group(1),
                    "purpose": purpose.group(1).strip(),
                    "instruction": " ".join(
                        part.strip() for part in instruction.group(1).splitlines()
                    ),
                }
            )
    return tuple(modes)
