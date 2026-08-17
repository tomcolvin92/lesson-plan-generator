from __future__ import annotations

import json
import subprocess
from dataclasses import asdict
from pathlib import Path

from .config import load_lesson_objectives, load_tts_modes
from .generator import generate_lessons, generate_preview_lessons
from .models import AuditResult, Lesson
from .validators import validate_lessons


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "outputs" / "preview"


def _read_preview_objectives() -> list[dict[str, str | int]]:
    return [asdict(objective) for objective in load_lesson_objectives(3)]


def _read_objectives(limit: int) -> list[dict[str, str | int]]:
    return [asdict(objective) for objective in load_lesson_objectives(limit)]


def _write_json(lessons: tuple[Lesson, ...], audit: AuditResult, *, review_gate: str) -> None:
    generated = [lesson.number for lesson in lessons]
    last_lesson = max(generated)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "metadata": {
            "scope": f"manual-review Lessons 1–{last_lesson}",
            "generated_lessons": generated,
            "full_goal_lessons": 60,
            "review_gate": review_gate,
            "dialogues_start_at_lesson": 6,
            "stories_start_at_lesson": 6,
        },
        "lesson_objectives": _read_objectives(last_lesson),
        "tts_modes": list(load_tts_modes()),
        "lessons": [asdict(lesson) for lesson in lessons],
        "audit": audit.to_dict(),
    }
    (OUTPUT_DIR / "preview_data.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def _write_audit(audit: AuditResult, *, last_lesson: int) -> None:
    status = "PASS" if audit.passed else "FAIL"
    later_start = last_lesson + 1
    lines = [
        "# Mandarin workbook preview audit",
        "",
        f"Overall status: **{status}**",
        "",
        "## Scope",
        "",
        f"- Generated lessons: 1–{last_lesson}",
        "- Manual review gate: active",
        f"- Lessons {later_start}–60: not generated",
        "- Dialogues and stories: required from lesson 6 onward",
        "",
        "## Counts",
        "",
        f"- Lessons: {audit.checks.get('lessons', 0)}",
        f"- Vocabulary items: {audit.checks.get('vocabulary_items', 0)}",
        f"- Controlled sentences: {audit.checks.get('sentences', 0)}",
        f"- Dialogue turns: {audit.checks.get('dialogue_turns', 0)}",
        f"- Story sentences: {audit.checks.get('story_sentences', 0)}",
        f"- Warnings: {audit.checks.get('warnings', 0)}",
        "",
        "## Validator results",
        "",
    ]
    if audit.passed:
        lines.extend(
            [
                "- PASS: no future-vocabulary references",
                "- PASS: no duplicate Chinese lines within a lesson",
                "- PASS: no single-word standalone sentences",
                "- PASS: all Chinese lines have pinyin, literal English, and natural English",
                "- PASS: no blocked unnatural Mandarin patterns",
                "- PASS: dialogue/story content gate",
                "- PASS: dialogue alternation validator",
                "- PASS: story coherence validator",
            ]
        )
    else:
        for issue in audit.issues:
            location = f" ({issue.line_id})" if issue.line_id else ""
            lines.append(f"- FAIL [{issue.rule}]{location}: {issue.message}")
    if audit.warnings:
        lines.extend(["", "## Warnings", ""])
        for warning in audit.warnings:
            location = f" ({warning.line_id})" if warning.line_id else ""
            lines.append(f"- WARN [{warning.rule}]{location}: {warning.message}")
    lines.extend(
        [
            "",
            "## Curriculum alignment",
            "",
            "Lesson titles, goals, vocabulary themes, grammar notes, and pronunciation focuses",
            f"are loaded from `data/lesson_plan.yaml`. The Lessons 1–{last_lesson} content has been built",
            "around those objectives and remains subject to manual language review.",
            "",
            "## Manual review checkpoint",
            "",
            "Review vocabulary sequencing, sentence naturalness, translations, and workbook layout.",
            f"Do not generate lessons {later_start}–60 until this stage is explicitly approved.",
            "",
        ]
    )
    (OUTPUT_DIR / "audit_report.md").write_text("\n".join(lines), encoding="utf-8")


def build_preview(export_workbook: bool = True) -> AuditResult:
    lessons = generate_preview_lessons()
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_3")
    _write_audit(audit, last_lesson=3)
    if not audit.passed:
        raise RuntimeError(f"Preview failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lessons_one_to_six(*, approved: bool, export_workbook: bool = True) -> AuditResult:
    lessons = generate_lessons(6, approved_for_six=approved)
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_6")
    _write_audit(audit, last_lesson=6)
    if not audit.passed:
        raise RuntimeError(f"Lessons 1–6 failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lessons_one_to_ten(*, approved: bool, export_workbook: bool = True) -> AuditResult:
    lessons = generate_lessons(10, approved_for_ten=approved)
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_10")
    _write_audit(audit, last_lesson=10)
    if not audit.passed:
        raise RuntimeError(f"Lessons 1–10 failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lessons_one_to_eleven(*, approved: bool, export_workbook: bool = True) -> AuditResult:
    lessons = generate_lessons(11, approved_for_ten=approved, approved_for_eleven=approved)
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_11")
    _write_audit(audit, last_lesson=11)
    if not audit.passed:
        raise RuntimeError(f"Lessons 1–11 failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lessons_one_to_twelve(*, approved: bool, export_workbook: bool = True) -> AuditResult:
    lessons = generate_lessons(
        12,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_12")
    _write_audit(audit, last_lesson=12)
    if not audit.passed:
        raise RuntimeError(f"Lessons 1–12 failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lessons_one_to_thirteen(*, approved: bool, export_workbook: bool = True) -> AuditResult:
    lessons = generate_lessons(
        13,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_13")
    _write_audit(audit, last_lesson=13)
    if not audit.passed:
        raise RuntimeError(f"Lessons 1–13 failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lessons_one_to_fourteen(*, approved: bool, export_workbook: bool = True) -> AuditResult:
    lessons = generate_lessons(
        14,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
        approved_for_fourteen=approved,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_14")
    _write_audit(audit, last_lesson=14)
    if not audit.passed:
        raise RuntimeError(f"Lessons 1–14 failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lessons_one_to_fifteen(*, approved: bool, export_workbook: bool = True) -> AuditResult:
    lessons = generate_lessons(
        15,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
        approved_for_fourteen=approved,
        approved_for_fifteen=approved,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_15")
    _write_audit(audit, last_lesson=15)
    if not audit.passed:
        raise RuntimeError(f"Lessons 1–15 failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lesson_sixteen_preview(*, approved: bool, export_workbook: bool = False) -> AuditResult:
    lessons = generate_lessons(
        16,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
        approved_for_fourteen=approved,
        approved_for_fifteen=approved,
        approved_for_sixteen=approved,
        lesson_sixteen_preview=True,
    )
    audit = validate_lessons(lessons, preview_lessons={16})
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_16_WORDS_SENTENCES_PREVIEW")
    _write_audit(audit, last_lesson=16)
    if not audit.passed:
        raise RuntimeError(f"Lesson 16 preview failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lesson_seventeen_preview(*, approved: bool, export_workbook: bool = False) -> AuditResult:
    lessons = generate_lessons(
        17,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
        approved_for_fourteen=approved,
        approved_for_fifteen=approved,
        approved_for_sixteen=approved,
        approved_for_seventeen=approved,
        lesson_sixteen_preview=True,
        lesson_seventeen_preview=True,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_17_REVIEW")
    _write_audit(audit, last_lesson=17)
    if not audit.passed:
        raise RuntimeError(f"Lesson 17 preview failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lesson_eighteen_preview(*, approved: bool, export_workbook: bool = False) -> AuditResult:
    lessons = generate_lessons(
        18,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
        approved_for_fourteen=approved,
        approved_for_fifteen=approved,
        approved_for_sixteen=approved,
        approved_for_seventeen=approved,
        approved_for_eighteen=approved,
        lesson_sixteen_preview=True,
        lesson_seventeen_preview=True,
        lesson_eighteen_preview=True,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_18_REVIEW")
    _write_audit(audit, last_lesson=18)
    if not audit.passed:
        raise RuntimeError(f"Lesson 18 preview failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lesson_nineteen_preview(*, approved: bool, export_workbook: bool = False) -> AuditResult:
    lessons = generate_lessons(
        19,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
        approved_for_fourteen=approved,
        approved_for_fifteen=approved,
        approved_for_sixteen=approved,
        approved_for_seventeen=approved,
        approved_for_eighteen=approved,
        approved_for_nineteen=approved,
        lesson_sixteen_preview=True,
        lesson_seventeen_preview=True,
        lesson_eighteen_preview=True,
        lesson_nineteen_preview=True,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_19_REVIEW")
    _write_audit(audit, last_lesson=19)
    if not audit.passed:
        raise RuntimeError(f"Lesson 19 preview failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lesson_twenty_preview(*, approved: bool, export_workbook: bool = False) -> AuditResult:
    lessons = generate_lessons(
        20,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
        approved_for_fourteen=approved,
        approved_for_fifteen=approved,
        approved_for_sixteen=approved,
        approved_for_seventeen=approved,
        approved_for_eighteen=approved,
        approved_for_nineteen=approved,
        approved_for_twenty=approved,
        lesson_sixteen_preview=True,
        lesson_seventeen_preview=True,
        lesson_eighteen_preview=True,
        lesson_nineteen_preview=True,
        lesson_twenty_preview=True,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_20_REVIEW")
    _write_audit(audit, last_lesson=20)
    if not audit.passed:
        raise RuntimeError(f"Lesson 20 preview failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lesson_twenty_one_preview(*, approved: bool, export_workbook: bool = False) -> AuditResult:
    lessons = generate_lessons(
        21,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
        approved_for_fourteen=approved,
        approved_for_fifteen=approved,
        approved_for_sixteen=approved,
        approved_for_seventeen=approved,
        approved_for_eighteen=approved,
        approved_for_nineteen=approved,
        approved_for_twenty=approved,
        approved_for_twenty_one=approved,
        lesson_sixteen_preview=True,
        lesson_seventeen_preview=True,
        lesson_eighteen_preview=True,
        lesson_nineteen_preview=True,
        lesson_twenty_preview=True,
        lesson_twenty_one_preview=True,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_21_REVIEW")
    _write_audit(audit, last_lesson=21)
    if not audit.passed:
        raise RuntimeError(f"Lesson 21 preview failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lesson_twenty_two_preview(*, approved: bool, export_workbook: bool = False) -> AuditResult:
    lessons = generate_lessons(
        22,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
        approved_for_fourteen=approved,
        approved_for_fifteen=approved,
        approved_for_sixteen=approved,
        approved_for_seventeen=approved,
        approved_for_eighteen=approved,
        approved_for_nineteen=approved,
        approved_for_twenty=approved,
        approved_for_twenty_one=approved,
        approved_for_twenty_two=approved,
        lesson_sixteen_preview=True,
        lesson_seventeen_preview=True,
        lesson_eighteen_preview=True,
        lesson_nineteen_preview=True,
        lesson_twenty_preview=True,
        lesson_twenty_one_preview=True,
        lesson_twenty_two_preview=True,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_22_REVIEW")
    _write_audit(audit, last_lesson=22)
    if not audit.passed:
        raise RuntimeError(f"Lesson 22 preview failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lesson_twenty_three_preview(*, approved: bool, export_workbook: bool = False) -> AuditResult:
    lessons = generate_lessons(
        23,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
        approved_for_fourteen=approved,
        approved_for_fifteen=approved,
        approved_for_sixteen=approved,
        approved_for_seventeen=approved,
        approved_for_eighteen=approved,
        approved_for_nineteen=approved,
        approved_for_twenty=approved,
        approved_for_twenty_one=approved,
        approved_for_twenty_two=approved,
        approved_for_twenty_three=approved,
        lesson_sixteen_preview=True,
        lesson_seventeen_preview=True,
        lesson_eighteen_preview=True,
        lesson_nineteen_preview=True,
        lesson_twenty_preview=True,
        lesson_twenty_one_preview=True,
        lesson_twenty_two_preview=True,
        lesson_twenty_three_preview=True,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_23_REVIEW")
    _write_audit(audit, last_lesson=23)
    if not audit.passed:
        raise RuntimeError(f"Lesson 23 preview failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lesson_twenty_four_preview(*, approved: bool, export_workbook: bool = False) -> AuditResult:
    lessons = generate_lessons(
        24,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
        approved_for_fourteen=approved,
        approved_for_fifteen=approved,
        approved_for_sixteen=approved,
        approved_for_seventeen=approved,
        approved_for_eighteen=approved,
        approved_for_nineteen=approved,
        approved_for_twenty=approved,
        approved_for_twenty_one=approved,
        approved_for_twenty_two=approved,
        approved_for_twenty_three=approved,
        approved_for_twenty_four=approved,
        lesson_sixteen_preview=True,
        lesson_seventeen_preview=True,
        lesson_eighteen_preview=True,
        lesson_nineteen_preview=True,
        lesson_twenty_preview=True,
        lesson_twenty_one_preview=True,
        lesson_twenty_two_preview=True,
        lesson_twenty_three_preview=True,
        lesson_twenty_four_preview=True,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_24_REVIEW")
    _write_audit(audit, last_lesson=24)
    if not audit.passed:
        raise RuntimeError(f"Lesson 24 preview failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lesson_twenty_five_preview(*, approved: bool, export_workbook: bool = False) -> AuditResult:
    lessons = generate_lessons(
        25,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
        approved_for_fourteen=approved,
        approved_for_fifteen=approved,
        approved_for_sixteen=approved,
        approved_for_seventeen=approved,
        approved_for_eighteen=approved,
        approved_for_nineteen=approved,
        approved_for_twenty=approved,
        approved_for_twenty_one=approved,
        approved_for_twenty_two=approved,
        approved_for_twenty_three=approved,
        approved_for_twenty_four=approved,
        approved_for_twenty_five=approved,
        lesson_sixteen_preview=True,
        lesson_seventeen_preview=True,
        lesson_eighteen_preview=True,
        lesson_nineteen_preview=True,
        lesson_twenty_preview=True,
        lesson_twenty_one_preview=True,
        lesson_twenty_two_preview=True,
        lesson_twenty_three_preview=True,
        lesson_twenty_four_preview=True,
        lesson_twenty_five_preview=True,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_25_REVIEW")
    _write_audit(audit, last_lesson=25)
    if not audit.passed:
        raise RuntimeError(f"Lesson 25 preview failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lesson_twenty_six_preview(*, approved: bool, export_workbook: bool = False) -> AuditResult:
    lessons = generate_lessons(
        26,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
        approved_for_fourteen=approved,
        approved_for_fifteen=approved,
        approved_for_sixteen=approved,
        approved_for_seventeen=approved,
        approved_for_eighteen=approved,
        approved_for_nineteen=approved,
        approved_for_twenty=approved,
        approved_for_twenty_one=approved,
        approved_for_twenty_two=approved,
        approved_for_twenty_three=approved,
        approved_for_twenty_four=approved,
        approved_for_twenty_five=approved,
        approved_for_twenty_six=approved,
        lesson_sixteen_preview=True,
        lesson_seventeen_preview=True,
        lesson_eighteen_preview=True,
        lesson_nineteen_preview=True,
        lesson_twenty_preview=True,
        lesson_twenty_one_preview=True,
        lesson_twenty_two_preview=True,
        lesson_twenty_three_preview=True,
        lesson_twenty_four_preview=True,
        lesson_twenty_five_preview=True,
        lesson_twenty_six_preview=True,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_26_REVIEW")
    _write_audit(audit, last_lesson=26)
    if not audit.passed:
        raise RuntimeError(f"Lesson 26 preview failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lesson_twenty_seven_preview(*, approved: bool, export_workbook: bool = False) -> AuditResult:
    lessons = generate_lessons(
        27,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
        approved_for_fourteen=approved,
        approved_for_fifteen=approved,
        approved_for_sixteen=approved,
        approved_for_seventeen=approved,
        approved_for_eighteen=approved,
        approved_for_nineteen=approved,
        approved_for_twenty=approved,
        approved_for_twenty_one=approved,
        approved_for_twenty_two=approved,
        approved_for_twenty_three=approved,
        approved_for_twenty_four=approved,
        approved_for_twenty_five=approved,
        approved_for_twenty_six=approved,
        approved_for_twenty_seven=approved,
        lesson_sixteen_preview=True,
        lesson_seventeen_preview=True,
        lesson_eighteen_preview=True,
        lesson_nineteen_preview=True,
        lesson_twenty_preview=True,
        lesson_twenty_one_preview=True,
        lesson_twenty_two_preview=True,
        lesson_twenty_three_preview=True,
        lesson_twenty_four_preview=True,
        lesson_twenty_five_preview=True,
        lesson_twenty_six_preview=True,
        lesson_twenty_seven_preview=True,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_27_REVIEW")
    _write_audit(audit, last_lesson=27)
    if not audit.passed:
        raise RuntimeError(f"Lesson 27 preview failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lesson_twenty_eight_preview(*, approved: bool, export_workbook: bool = False) -> AuditResult:
    lessons = generate_lessons(
        28,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
        approved_for_fourteen=approved,
        approved_for_fifteen=approved,
        approved_for_sixteen=approved,
        approved_for_seventeen=approved,
        approved_for_eighteen=approved,
        approved_for_nineteen=approved,
        approved_for_twenty=approved,
        approved_for_twenty_one=approved,
        approved_for_twenty_two=approved,
        approved_for_twenty_three=approved,
        approved_for_twenty_four=approved,
        approved_for_twenty_five=approved,
        approved_for_twenty_six=approved,
        approved_for_twenty_seven=approved,
        approved_for_twenty_eight=approved,
        lesson_sixteen_preview=True,
        lesson_seventeen_preview=True,
        lesson_eighteen_preview=True,
        lesson_nineteen_preview=True,
        lesson_twenty_preview=True,
        lesson_twenty_one_preview=True,
        lesson_twenty_two_preview=True,
        lesson_twenty_three_preview=True,
        lesson_twenty_four_preview=True,
        lesson_twenty_five_preview=True,
        lesson_twenty_six_preview=True,
        lesson_twenty_seven_preview=True,
        lesson_twenty_eight_preview=True,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_28_REVIEW")
    _write_audit(audit, last_lesson=28)
    if not audit.passed:
        raise RuntimeError(f"Lesson 28 preview failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lesson_twenty_nine_preview(*, approved: bool, export_workbook: bool = False) -> AuditResult:
    lessons = generate_lessons(
        29,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
        approved_for_fourteen=approved,
        approved_for_fifteen=approved,
        approved_for_sixteen=approved,
        approved_for_seventeen=approved,
        approved_for_eighteen=approved,
        approved_for_nineteen=approved,
        approved_for_twenty=approved,
        approved_for_twenty_one=approved,
        approved_for_twenty_two=approved,
        approved_for_twenty_three=approved,
        approved_for_twenty_four=approved,
        approved_for_twenty_five=approved,
        approved_for_twenty_six=approved,
        approved_for_twenty_seven=approved,
        approved_for_twenty_eight=approved,
        approved_for_twenty_nine=approved,
        lesson_sixteen_preview=True,
        lesson_seventeen_preview=True,
        lesson_eighteen_preview=True,
        lesson_nineteen_preview=True,
        lesson_twenty_preview=True,
        lesson_twenty_one_preview=True,
        lesson_twenty_two_preview=True,
        lesson_twenty_three_preview=True,
        lesson_twenty_four_preview=True,
        lesson_twenty_five_preview=True,
        lesson_twenty_six_preview=True,
        lesson_twenty_seven_preview=True,
        lesson_twenty_eight_preview=True,
        lesson_twenty_nine_preview=True,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_29_REVIEW")
    _write_audit(audit, last_lesson=29)
    if not audit.passed:
        raise RuntimeError(f"Lesson 29 preview failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lesson_thirty_preview(*, approved: bool, export_workbook: bool = False) -> AuditResult:
    lessons = generate_lessons(
        30,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
        approved_for_fourteen=approved,
        approved_for_fifteen=approved,
        approved_for_sixteen=approved,
        approved_for_seventeen=approved,
        approved_for_eighteen=approved,
        approved_for_nineteen=approved,
        approved_for_twenty=approved,
        approved_for_twenty_one=approved,
        approved_for_twenty_two=approved,
        approved_for_twenty_three=approved,
        approved_for_twenty_four=approved,
        approved_for_twenty_five=approved,
        approved_for_twenty_six=approved,
        approved_for_twenty_seven=approved,
        approved_for_twenty_eight=approved,
        approved_for_twenty_nine=approved,
        approved_for_thirty=approved,
        lesson_sixteen_preview=True,
        lesson_seventeen_preview=True,
        lesson_eighteen_preview=True,
        lesson_nineteen_preview=True,
        lesson_twenty_preview=True,
        lesson_twenty_one_preview=True,
        lesson_twenty_two_preview=True,
        lesson_twenty_three_preview=True,
        lesson_twenty_four_preview=True,
        lesson_twenty_five_preview=True,
        lesson_twenty_six_preview=True,
        lesson_twenty_seven_preview=True,
        lesson_twenty_eight_preview=True,
        lesson_twenty_nine_preview=True,
        lesson_thirty_preview=True,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_30_REVIEW")
    _write_audit(audit, last_lesson=30)
    if not audit.passed:
        raise RuntimeError(f"Lesson 30 preview failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit


def build_lesson_thirty_one_preview(*, approved: bool, export_workbook: bool = False) -> AuditResult:
    lessons = generate_lessons(
        31,
        approved_for_ten=approved,
        approved_for_eleven=approved,
        approved_for_twelve=approved,
        approved_for_thirteen=approved,
        approved_for_fourteen=approved,
        approved_for_fifteen=approved,
        approved_for_sixteen=approved,
        approved_for_seventeen=approved,
        approved_for_eighteen=approved,
        approved_for_nineteen=approved,
        approved_for_twenty=approved,
        approved_for_twenty_one=approved,
        approved_for_twenty_two=approved,
        approved_for_twenty_three=approved,
        approved_for_twenty_four=approved,
        approved_for_twenty_five=approved,
        approved_for_twenty_six=approved,
        approved_for_twenty_seven=approved,
        approved_for_twenty_eight=approved,
        approved_for_twenty_nine=approved,
        approved_for_thirty=approved,
        approved_for_thirty_one=approved,
        lesson_sixteen_preview=True,
        lesson_seventeen_preview=True,
        lesson_eighteen_preview=True,
        lesson_nineteen_preview=True,
        lesson_twenty_preview=True,
        lesson_twenty_one_preview=True,
        lesson_twenty_two_preview=True,
        lesson_twenty_three_preview=True,
        lesson_twenty_four_preview=True,
        lesson_twenty_five_preview=True,
        lesson_twenty_six_preview=True,
        lesson_twenty_seven_preview=True,
        lesson_twenty_eight_preview=True,
        lesson_twenty_nine_preview=True,
        lesson_thirty_preview=True,
        lesson_thirty_one_preview=True,
    )
    audit = validate_lessons(lessons)
    _write_json(lessons, audit, review_gate="STOP_AFTER_LESSON_31_REVIEW")
    _write_audit(audit, last_lesson=31)
    if not audit.passed:
        raise RuntimeError(f"Lesson 31 preview failed validation with {len(audit.issues)} issue(s).")
    if export_workbook:
        node = "/Users/tomcolvin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
        subprocess.run(
            [node, str(ROOT / "scripts" / "build_preview_workbook.mjs")],
            cwd=ROOT,
            check=True,
        )
    return audit
