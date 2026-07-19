from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class VocabularyItem:
    id: str
    lesson: int
    chinese: str
    pinyin: str
    pronunciation_guide: str
    literal_english: str
    natural_english: str
    item_type: str
    notes: str
    communicative_function: str


@dataclass(frozen=True)
class Line:
    id: str
    chinese: str
    pinyin: str
    pronunciation_guide: str
    literal_english: str
    natural_english: str
    vocabulary_ids: tuple[str, ...]
    grammar_note: str
    communicative_function: str
    quality_status: str = "PASS"
    conversation_move: str = ""
    speaker: str | None = None


@dataclass(frozen=True)
class Story:
    title: str
    situation: str
    actors: tuple[str, ...]
    location: str
    lines: tuple[Line, ...]


@dataclass(frozen=True)
class Lesson:
    number: int
    title: str
    communicative_goal: str
    vocabulary_focus: str
    grammar_focus: str
    dialogue_focus: str
    story_context: str
    pronunciation_focus: str
    notes: str
    vocabulary: tuple[VocabularyItem, ...]
    sentences: tuple[Line, ...]
    dialogue: tuple[Line, ...] = ()
    story: Story | None = None


@dataclass(frozen=True)
class ValidationIssue:
    lesson: int
    rule: str
    message: str
    line_id: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class AuditResult:
    issues: list[ValidationIssue] = field(default_factory=list)
    warnings: list[ValidationIssue] = field(default_factory=list)
    checks: dict[str, int] = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return not self.issues

    def to_dict(self) -> dict[str, Any]:
        return {
            "passed": self.passed,
            "checks": self.checks,
            "issues": [issue.to_dict() for issue in self.issues],
            "warnings": [warning.to_dict() for warning in self.warnings],
        }
