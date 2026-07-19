from __future__ import annotations

import re
from collections import Counter

from .catalog import ASSUMED_VOCABULARY, vocabulary_by_id
from .config import load_validation_policy
from .models import AuditResult, Lesson, Line, ValidationIssue


MALFORMED_ENGLISH_PATTERNS = (
    re.compile(r"\bI to\b", re.IGNORECASE),
    re.compile(r"\bto to\b", re.IGNORECASE),
    re.compile(r"\bI want to to want\b", re.IGNORECASE),
)

LEGACY_ASSUMED_VOCABULARY_OVERLAP = {"一", "周六", "周日"}


def _all_lines(lesson: Lesson) -> tuple[Line, ...]:
    story_lines = lesson.story.lines if lesson.story else ()
    return lesson.sentences + lesson.dialogue + story_lines


def validate_lessons(lessons: tuple[Lesson, ...], *, preview_lessons: set[int] | None = None) -> AuditResult:
    result = AuditResult()
    vocab = vocabulary_by_id()
    policy = load_validation_policy()
    preview_lessons = preview_lessons or set()
    lesson_numbers = {lesson.number for lesson in lessons}
    _validate_course_vocabulary_sequence(lessons, policy, result)

    for lesson in lessons:
        _validate_lesson_metadata(lesson, result)
        _validate_vocabulary(lesson, result)
        if len(lesson.vocabulary) != 25:
            result.issues.append(ValidationIssue(lesson.number, "lesson_shape", f"Expected 25 vocabulary items; found {len(lesson.vocabulary)}."))
        if len(lesson.sentences) != 60:
            result.issues.append(ValidationIssue(lesson.number, "lesson_shape", f"Expected 60 sentences; found {len(lesson.sentences)}."))
        if lesson.number <= 5 and (lesson.dialogue or lesson.story):
            result.issues.append(ValidationIssue(lesson.number, "content_gate", "Dialogues and stories are forbidden before lesson 6."))
        if lesson.number > 5 and lesson.number not in preview_lessons:
            if not 10 <= len(lesson.dialogue) <= 20:
                result.issues.append(ValidationIssue(lesson.number, "dialogue_length", "Dialogue must contain 10–20 turns."))
            if lesson.story is None or len(lesson.story.lines) != 20:
                result.issues.append(ValidationIssue(lesson.number, "story_length", "Story must contain exactly 20 sentences."))

        line_groups = {
            "sentence": lesson.sentences,
            "dialogue": lesson.dialogue,
            "story": lesson.story.lines if lesson.story else (),
        }
        for line_type, lines in line_groups.items():
            chinese_counts = Counter(_normalize(line.chinese) for line in lines)
            for text, count in chinese_counts.items():
                if count > 1:
                    result.issues.append(
                        ValidationIssue(
                            lesson.number,
                            "duplicate_line",
                            f"Duplicate {line_type} line appears {count} times: {text}",
                        )
                    )
            _validate_sentence_start_diversity(lesson, line_type, lines, policy.repeated_start_threshold, result)

        for line in _all_lines(lesson):
            _validate_line(lesson, line, vocab, policy, result)

        _validate_dialogue(lesson, result)
        _validate_story(lesson, result)

    result.checks = {
        "lessons": len(lessons),
        "vocabulary_items": sum(len(lesson.vocabulary) for lesson in lessons),
        "sentences": sum(len(lesson.sentences) for lesson in lessons),
        "dialogue_turns": sum(len(lesson.dialogue) for lesson in lessons),
        "story_sentences": sum(len(lesson.story.lines) if lesson.story else 0 for lesson in lessons),
        "lessons_present": len(lesson_numbers),
        "warnings": len(result.warnings),
    }
    return result


def _validate_course_vocabulary_sequence(lessons: tuple[Lesson, ...], policy, result: AuditResult) -> None:
    first_seen: dict[str, tuple[int, str]] = {}
    first_seen.update({item.chinese: (item.lesson, item.id) for item in ASSUMED_VOCABULARY})
    prior_items: list[str] = [item.chinese for item in ASSUMED_VOCABULARY]
    allowed_compositional = set(policy.allowed_compositional_vocabulary)
    for lesson in lessons:
        for item in lesson.vocabulary:
            prior = first_seen.get(item.chinese)
            if prior:
                prior_lesson, prior_id = prior
                if prior_lesson == 0 and item.chinese not in LEGACY_ASSUMED_VOCABULARY_OVERLAP:
                    result.issues.append(
                        ValidationIssue(
                            lesson.number,
                            "assumed_support_vocabulary_item",
                            f"{item.chinese} is assumed support vocabulary; use it in sentence practice rather than counting it as a new lesson item.",
                            item.id,
                        )
                    )
                elif prior_lesson != 0:
                    result.issues.append(
                        ValidationIssue(
                            lesson.number,
                            "duplicate_vocabulary_item",
                            f"{item.chinese} is already introduced in Lesson {prior_lesson} as {prior_id}; later lesson vocabulary should be new.",
                            item.id,
                        )
                    )
            parts = _segment_from_prior_items(item.chinese, prior_items)
            if parts and item.chinese not in allowed_compositional:
                result.issues.append(
                    ValidationIssue(
                        lesson.number,
                        "compositional_vocabulary_item",
                        f"{item.chinese} can be built from earlier vocabulary: {' + '.join(parts)}. Count it as sentence practice, or add it to allowed_compositional_vocabulary if it is an intentional spoken chunk.",
                        item.id,
                    )
                )
            if not prior:
                first_seen[item.chinese] = (lesson.number, item.id)
            prior_items.append(item.chinese)


def _segment_from_prior_items(text: str, prior_items: list[str]) -> list[str] | None:
    tokens = sorted({item for item in prior_items if item and item != text}, key=len, reverse=True)
    if not tokens:
        return None
    memo: dict[str, list[str] | None] = {}

    def segment(remaining: str) -> list[str] | None:
        if not remaining:
            return []
        if remaining in memo:
            return memo[remaining]
        for token in tokens:
            if remaining.startswith(token):
                tail = segment(remaining[len(token) :])
                if tail is not None:
                    memo[remaining] = [token] + tail
                    return memo[remaining]
        memo[remaining] = None
        return None

    parts = segment(text)
    if parts and len(parts) >= 2:
        return parts
    return None


def _normalize(text: str) -> str:
    return re.sub(r"[，。？！、；：\s]", "", text)


def _validate_lesson_metadata(lesson: Lesson, result: AuditResult) -> None:
    fields = (
        "title",
        "communicative_goal",
        "vocabulary_focus",
        "grammar_focus",
        "dialogue_focus",
        "story_context",
        "pronunciation_focus",
        "notes",
    )
    for field_name in fields:
        if not str(getattr(lesson, field_name)).strip():
            result.issues.append(
                ValidationIssue(lesson.number, "empty_required_field", f"Missing lesson field: {field_name}.")
            )


def _validate_vocabulary(lesson: Lesson, result: AuditResult) -> None:
    fields = (
        "chinese",
        "pinyin",
        "pronunciation_guide",
        "natural_english",
        "item_type",
        "notes",
        "communicative_function",
    )
    for item in lesson.vocabulary:
        for field_name in fields:
            if not str(getattr(item, field_name)).strip():
                result.issues.append(
                    ValidationIssue(
                        lesson.number,
                        "empty_required_field",
                        f"{item.id} is missing vocabulary field: {field_name}.",
                    )
                )


def _validate_line(lesson: Lesson, line: Line, vocab: dict, policy, result: AuditResult) -> None:
    for field_name in (
        "chinese",
        "pinyin",
        "pronunciation_guide",
        "literal_english",
        "natural_english",
        "grammar_note",
        "communicative_function",
        "quality_status",
    ):
        if not getattr(line, field_name).strip():
            result.issues.append(
                ValidationIssue(lesson.number, "empty_required_field", f"Missing {field_name}.", line.id)
            )

    normalized = _normalize(line.chinese)
    bare_line = line.chinese.rstrip("。！？")
    allowed_single = set(policy.allowed_single_word_conversation_lines)
    if (
        len(normalized) < 3
        or bare_line in {item.chinese for item in vocab.values()}
    ) and bare_line not in allowed_single:
        result.issues.append(ValidationIssue(lesson.number, "standalone_word", "Line is a single standalone word/chunk.", line.id))

    for vocab_id in line.vocabulary_ids:
        item = vocab.get(vocab_id)
        if item is None:
            result.issues.append(ValidationIssue(lesson.number, "unknown_vocabulary", f"Unknown vocabulary ID: {vocab_id}", line.id))
        elif item.lesson > lesson.number:
            result.issues.append(
                ValidationIssue(
                    lesson.number,
                    "future_vocabulary",
                    f"{item.chinese} belongs to lesson {item.lesson}.",
                    line.id,
                )
            )

    for pattern in policy.banned_chinese_patterns:
        if pattern.rstrip("?？") in normalized:
            result.issues.append(
                ValidationIssue(
                    lesson.number,
                    "banned_phrase_pattern",
                    f"Rejected configured Mandarin pattern: {pattern}",
                    line.id,
                )
            )

    if any(pattern.search(line.natural_english) for pattern in MALFORMED_ENGLISH_PATTERNS):
        result.issues.append(
            ValidationIssue(
                lesson.number,
                "malformed_english",
                f"Natural English appears malformed: {line.natural_english}",
                line.id,
            )
        )

    new_items = sum(1 for vocab_id in line.vocabulary_ids if vocab.get(vocab_id) and vocab[vocab_id].lesson == lesson.number)
    if new_items > 5:
        result.warnings.append(
            ValidationIssue(
                lesson.number,
                "too_many_new_items_in_one_line",
                f"Line uses {new_items} newly introduced items.",
                line.id,
            )
        )


def _validate_sentence_start_diversity(
    lesson: Lesson,
    line_type: str,
    lines: tuple[Line, ...],
    threshold: float,
    result: AuditResult,
) -> None:
    if len(lines) < 10:
        return
    starts = Counter(_normalize(line.chinese)[:2] for line in lines)
    start, count = starts.most_common(1)[0]
    ratio = count / len(lines)
    if ratio > threshold:
        result.warnings.append(
            ValidationIssue(
                lesson.number,
                "too_many_same_sentence_starts",
                f"{count}/{len(lines)} {line_type} lines begin with {start} ({ratio:.0%}).",
            )
        )


def _validate_dialogue(lesson: Lesson, result: AuditResult) -> None:
    if not lesson.dialogue:
        return
    previous_speaker: str | None = None
    speakers: set[str] = set()
    for turn in lesson.dialogue:
        if not turn.speaker:
            result.issues.append(ValidationIssue(lesson.number, "dialogue_speaker", "Dialogue turn has no speaker.", turn.id))
            continue
        speakers.add(turn.speaker)
        if turn.speaker == previous_speaker:
            result.issues.append(ValidationIssue(lesson.number, "dialogue_alternation", "Dialogue speakers do not alternate.", turn.id))
        previous_speaker = turn.speaker
    if len(speakers) != 2:
        result.issues.append(ValidationIssue(lesson.number, "dialogue_speakers", f"Expected exactly two speakers; found {len(speakers)}."))


def _validate_story(lesson: Lesson, result: AuditResult) -> None:
    if lesson.story is None:
        return
    story = lesson.story
    if not story.situation.strip() or not story.location.strip() or not story.actors:
        result.issues.append(ValidationIssue(lesson.number, "story_coherence", "Story needs one stated situation, a location, and recurring actors."))
        return
    combined = "".join(line.chinese for line in story.lines)
    actor_mentions = sum(combined.count(actor) for actor in story.actors)
    location_mentions = combined.count(story.location)
    if actor_mentions < 3:
        result.issues.append(ValidationIssue(lesson.number, "story_coherence", "Story actors do not recur enough to establish a coherent situation."))
    if location_mentions < 1:
        result.issues.append(ValidationIssue(lesson.number, "story_coherence", "Story never anchors its stated location."))
