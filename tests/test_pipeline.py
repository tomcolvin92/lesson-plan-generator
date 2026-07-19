from __future__ import annotations

import unittest
from collections import Counter
from dataclasses import replace

from mandarin_workbook.catalog import ASSUMED_VOCABULARY, VOCABULARY
from mandarin_workbook.generator import generate_lessons, generate_preview_lessons
from mandarin_workbook.models import Lesson, Line, Story
from mandarin_workbook.pipeline import _read_preview_objectives
from mandarin_workbook.validators import validate_lessons


class PreviewPipelineTests(unittest.TestCase):
    def test_preview_has_exact_requested_counts(self) -> None:
        lessons = generate_preview_lessons()
        self.assertEqual([lesson.number for lesson in lessons], [1, 2, 3])
        self.assertTrue(all(len(lesson.vocabulary) == 25 for lesson in lessons))
        self.assertTrue(all(len(lesson.sentences) == 60 for lesson in lessons))
        self.assertTrue(all(not lesson.dialogue and lesson.story is None for lesson in lessons))
        self.assertTrue(all(lesson.communicative_goal for lesson in lessons))
        self.assertTrue(all(line.pronunciation_guide for lesson in lessons for line in lesson.sentences))
        self.assertTrue(all(line.grammar_note for lesson in lessons for line in lesson.sentences))
        self.assertTrue(validate_lessons(lessons).passed)

    def test_preview_reads_the_first_three_curriculum_objectives(self) -> None:
        objectives = _read_preview_objectives()
        self.assertEqual([objective["lesson"] for objective in objectives], [1, 2, 3])
        self.assertEqual(objectives[0]["title"], "Hello, me and you")
        self.assertEqual(objectives[2]["communicative_goal"], "Say what you want and do not want")

    def test_preview_content_matches_the_objective_spine(self) -> None:
        lessons = generate_preview_lessons()
        lesson_two_words = {item.chinese for item in lessons[1].vocabulary}
        lesson_three_words = {item.chinese for item in lessons[2].vocabulary}
        self.assertTrue({"忙", "累", "开心", "怎么样"} <= lesson_two_words)
        self.assertTrue({"想", "喜欢", "这个", "那个"} <= lesson_three_words)

    def test_future_vocabulary_is_rejected(self) -> None:
        lesson = generate_preview_lessons()[0]
        bad = replace(lesson.sentences[0], vocabulary_ids=(VOCABULARY[3][0].id,))
        audit = validate_lessons((replace(lesson, sentences=(bad,) + lesson.sentences[1:]),))
        self.assertIn("future_vocabulary", {issue.rule for issue in audit.issues})

    def test_duplicate_and_unnatural_lines_are_rejected(self) -> None:
        lesson = generate_preview_lessons()[0]
        duplicate = replace(lesson.sentences[1], chinese=lesson.sentences[0].chinese)
        unnatural = replace(lesson.sentences[2], chinese="我有一个你。")
        changed = replace(lesson, sentences=(lesson.sentences[0], duplicate, unnatural) + lesson.sentences[3:])
        rules = {issue.rule for issue in validate_lessons((changed,)).issues}
        self.assertIn("duplicate_line", rules)
        self.assertIn("banned_phrase_pattern", rules)

    def test_compositional_vocabulary_items_are_rejected_without_exception(self) -> None:
        lessons = list(generate_preview_lessons())
        bad_item = replace(
            lessons[2].vocabulary[0],
            id="L03VX",
            chinese="我你",
            pinyin="wǒ nǐ",
            pronunciation_guide="wo ni",
            literal_english="I you",
            natural_english="I-you",
        )
        bad_lesson = replace(lessons[2], vocabulary=(bad_item,) + lessons[2].vocabulary[1:])
        audit = validate_lessons((lessons[0], lessons[1], bad_lesson))
        self.assertIn("compositional_vocabulary_item", {issue.rule for issue in audit.issues})

    def test_dialogue_must_alternate(self) -> None:
        base = generate_preview_lessons()[0].sentences[0]
        turns = tuple(replace(base, id=f"D{i}", chinese=f"你好，我是李明{i}。", speaker="A") for i in range(10))
        lesson = replace(generate_preview_lessons()[0], number=6, dialogue=turns)
        rules = {issue.rule for issue in validate_lessons((lesson,)).issues}
        self.assertIn("dialogue_alternation", rules)

    def test_story_requires_recurring_actors_and_location(self) -> None:
        base = generate_preview_lessons()[0].sentences[0]
        lines = tuple(replace(base, id=f"T{i}", chinese=f"你好，我是李明{i}。") for i in range(20))
        story = Story("fixture", "A visit to school", ("小王",), "学校", lines)
        lesson = replace(generate_preview_lessons()[0], number=6, story=story)
        rules = {issue.rule for issue in validate_lessons((lesson,)).issues}
        self.assertIn("story_coherence", rules)

    def test_malformed_english_is_rejected(self) -> None:
        lesson = generate_preview_lessons()[0]
        bad = replace(lesson.sentences[0], natural_english="I to drink I.")
        audit = validate_lessons((replace(lesson, sentences=(bad,) + lesson.sentences[1:]),))
        self.assertIn("malformed_english", {issue.rule for issue in audit.issues})

    def test_lessons_one_to_six_require_explicit_approval(self) -> None:
        with self.assertRaises(PermissionError):
            generate_lessons(6)
        lessons = generate_lessons(6, approved_for_six=True)
        self.assertEqual([lesson.number for lesson in lessons], [1, 2, 3, 4, 5, 6])
        self.assertTrue(all(len(lesson.vocabulary) == 25 for lesson in lessons))
        self.assertTrue(all(len(lesson.sentences) == 60 for lesson in lessons))
        self.assertTrue(all(not lesson.dialogue and lesson.story is None for lesson in lessons[:5]))
        self.assertEqual(len(lessons[5].story.lines), 20)
        self.assertTrue(10 <= len(lessons[5].dialogue) <= 20)
        self.assertTrue(validate_lessons(lessons).passed)

    def test_lessons_one_to_ten_require_explicit_approval(self) -> None:
        with self.assertRaises(PermissionError):
            generate_lessons(10)
        lessons = generate_lessons(10, approved_for_ten=True)
        self.assertEqual([lesson.number for lesson in lessons], list(range(1, 11)))
        self.assertTrue(all(len(lesson.vocabulary) == 25 for lesson in lessons))
        self.assertTrue(all(len(lesson.sentences) == 60 for lesson in lessons))
        self.assertTrue(all(not lesson.dialogue and lesson.story is None for lesson in lessons[:5]))
        self.assertTrue(all(10 <= len(lesson.dialogue) <= 20 for lesson in lessons[5:]))
        self.assertTrue(all(lesson.story is not None and len(lesson.story.lines) == 20 for lesson in lessons[5:]))
        self.assertTrue(validate_lessons(lessons).passed)

    def test_lessons_one_to_eleven_require_explicit_approval(self) -> None:
        with self.assertRaises(PermissionError):
            generate_lessons(11, approved_for_ten=True)
        lessons = generate_lessons(11, approved_for_ten=True, approved_for_eleven=True)
        self.assertEqual([lesson.number for lesson in lessons], list(range(1, 12)))
        self.assertTrue(all(len(lesson.vocabulary) == 25 for lesson in lessons))
        self.assertEqual(len(lessons[-1].sentences), 60)
        self.assertEqual(len(lessons[-1].dialogue), 12)
        self.assertIsNotNone(lessons[-1].story)
        self.assertEqual(len(lessons[-1].story.lines), 20)
        self.assertTrue(validate_lessons(lessons).passed)

    def test_lesson_eleven_sentences_are_novel_and_cover_the_new_items(self) -> None:
        lesson = generate_lessons(11, approved_for_ten=True, approved_for_eleven=True)[-1]
        chinese_lines = [line.chinese for line in lesson.sentences]
        self.assertEqual(len(chinese_lines), len(set(chinese_lines)))

        starts = Counter(line[:2] for line in chinese_lines)
        self.assertGreaterEqual(len(starts), 25)
        self.assertLessEqual(max(starts.values()), 5)

        sentence_text = "".join(chinese_lines)
        missing_items = [item.chinese for item in lesson.vocabulary if item.chinese not in sentence_text]
        self.assertEqual(missing_items, [])

    def test_lessons_one_to_twelve_require_explicit_approval(self) -> None:
        with self.assertRaises(PermissionError):
            generate_lessons(12, approved_for_ten=True, approved_for_eleven=True)
        lessons = generate_lessons(
            12,
            approved_for_ten=True,
            approved_for_eleven=True,
            approved_for_twelve=True,
        )
        self.assertEqual([lesson.number for lesson in lessons], list(range(1, 13)))
        self.assertTrue(all(len(lesson.vocabulary) == 25 for lesson in lessons))
        self.assertEqual(len(lessons[-1].sentences), 60)
        self.assertEqual(len(lessons[-1].dialogue), 12)
        self.assertIsNotNone(lessons[-1].story)
        self.assertEqual(len(lessons[-1].story.lines), 20)
        self.assertTrue(validate_lessons(lessons).passed)

    def test_lesson_twelve_sentences_are_novel_and_cover_the_new_items(self) -> None:
        lesson = generate_lessons(
            12,
            approved_for_ten=True,
            approved_for_eleven=True,
            approved_for_twelve=True,
        )[-1]
        chinese_lines = [line.chinese for line in lesson.sentences]
        self.assertEqual(len(chinese_lines), len(set(chinese_lines)))

        starts = Counter(line[:2] for line in chinese_lines)
        self.assertGreaterEqual(len(starts), 25)
        self.assertLessEqual(max(starts.values()), 5)

        sentence_text = "".join(chinese_lines)
        missing_items = [item.chinese for item in lesson.vocabulary if item.chinese not in sentence_text]
        self.assertEqual(missing_items, [])

    def test_lessons_one_to_thirteen_require_explicit_approval(self) -> None:
        with self.assertRaises(PermissionError):
            generate_lessons(
                13,
                approved_for_ten=True,
                approved_for_eleven=True,
                approved_for_twelve=True,
            )
        lessons = generate_lessons(
            13,
            approved_for_ten=True,
            approved_for_eleven=True,
            approved_for_twelve=True,
            approved_for_thirteen=True,
        )
        self.assertEqual([lesson.number for lesson in lessons], list(range(1, 14)))
        self.assertTrue(all(len(lesson.vocabulary) == 25 for lesson in lessons))
        self.assertEqual(len(lessons[-1].sentences), 60)
        self.assertEqual(len(lessons[-1].dialogue), 12)
        self.assertIsNotNone(lessons[-1].story)
        self.assertEqual(len(lessons[-1].story.lines), 20)
        self.assertTrue(validate_lessons(lessons).passed)

    def test_lesson_thirteen_sentences_are_novel_and_cover_the_new_items(self) -> None:
        lesson = generate_lessons(
            13,
            approved_for_ten=True,
            approved_for_eleven=True,
            approved_for_twelve=True,
            approved_for_thirteen=True,
        )[-1]
        chinese_lines = [line.chinese for line in lesson.sentences]
        self.assertEqual(len(chinese_lines), len(set(chinese_lines)))

        starts = Counter(line[:2] for line in chinese_lines)
        self.assertGreaterEqual(len(starts), 25)
        self.assertLessEqual(max(starts.values()), 5)

        sentence_text = "".join(chinese_lines)
        missing_items = [item.chinese for item in lesson.vocabulary if item.chinese not in sentence_text]
        self.assertEqual(missing_items, [])

    def test_lessons_one_to_fourteen_require_explicit_approval(self) -> None:
        with self.assertRaises(PermissionError):
            generate_lessons(
                14,
                approved_for_ten=True,
                approved_for_eleven=True,
                approved_for_twelve=True,
                approved_for_thirteen=True,
            )
        lessons = generate_lessons(
            14,
            approved_for_ten=True,
            approved_for_eleven=True,
            approved_for_twelve=True,
            approved_for_thirteen=True,
            approved_for_fourteen=True,
        )
        self.assertEqual([lesson.number for lesson in lessons], list(range(1, 15)))
        self.assertTrue(all(len(lesson.vocabulary) == 25 for lesson in lessons))
        self.assertEqual(len(lessons[-1].sentences), 60)
        self.assertEqual(len(lessons[-1].dialogue), 12)
        self.assertIsNotNone(lessons[-1].story)
        self.assertEqual(len(lessons[-1].story.lines), 20)
        self.assertTrue(validate_lessons(lessons).passed)

    def test_lesson_fourteen_sentences_are_novel_and_cover_the_new_items(self) -> None:
        lesson = generate_lessons(
            14,
            approved_for_ten=True,
            approved_for_eleven=True,
            approved_for_twelve=True,
            approved_for_thirteen=True,
            approved_for_fourteen=True,
        )[-1]
        chinese_lines = [line.chinese for line in lesson.sentences]
        self.assertEqual(len(chinese_lines), len(set(chinese_lines)))

        starts = Counter(line[:2] for line in chinese_lines)
        self.assertGreaterEqual(len(starts), 25)
        self.assertLessEqual(max(starts.values()), 5)

        sentence_text = "".join(chinese_lines)
        missing_items = [item.chinese for item in lesson.vocabulary if item.chinese not in sentence_text]
        self.assertEqual(missing_items, [])

    def test_lessons_one_to_fifteen_require_explicit_approval(self) -> None:
        with self.assertRaises(PermissionError):
            generate_lessons(
                15,
                approved_for_ten=True,
                approved_for_eleven=True,
                approved_for_twelve=True,
                approved_for_thirteen=True,
                approved_for_fourteen=True,
            )
        lessons = generate_lessons(
            15,
            approved_for_ten=True,
            approved_for_eleven=True,
            approved_for_twelve=True,
            approved_for_thirteen=True,
            approved_for_fourteen=True,
            approved_for_fifteen=True,
        )
        self.assertEqual([lesson.number for lesson in lessons], list(range(1, 16)))
        self.assertTrue(all(len(lesson.vocabulary) == 25 for lesson in lessons))
        self.assertEqual(len(lessons[-1].sentences), 60)
        self.assertEqual(len(lessons[-1].dialogue), 16)
        self.assertIsNotNone(lessons[-1].story)
        self.assertEqual(len(lessons[-1].story.lines), 20)
        self.assertTrue(validate_lessons(lessons).passed)

    def test_lesson_fifteen_sentences_are_novel_and_cover_the_new_items(self) -> None:
        lesson = generate_lessons(
            15,
            approved_for_ten=True,
            approved_for_eleven=True,
            approved_for_twelve=True,
            approved_for_thirteen=True,
            approved_for_fourteen=True,
            approved_for_fifteen=True,
        )[-1]
        chinese_lines = [line.chinese for line in lesson.sentences]
        self.assertEqual(len(chinese_lines), len(set(chinese_lines)))

        starts = Counter(line[:2] for line in chinese_lines)
        self.assertGreaterEqual(len(starts), 25)
        self.assertLessEqual(max(starts.values()), 5)

        sentence_text = "".join(chinese_lines)
        missing_items = [item.chinese for item in lesson.vocabulary if item.chinese not in sentence_text]
        self.assertEqual(missing_items, [])

    def test_assumed_numbers_and_weekdays_do_not_count_as_lesson_vocabulary(self) -> None:
        assumed = {item.chinese for item in ASSUMED_VOCABULARY}
        self.assertTrue({"二", "十", "星期一", "星期五", "周三"} <= assumed)
        lesson_words = {item.chinese for items in VOCABULARY.values() for item in items}
        self.assertFalse({"星期一", "星期五", "周三"} & lesson_words)

    def test_lesson_sixteen_preview_includes_story_and_dialogue(self) -> None:
        with self.assertRaises(PermissionError):
            generate_lessons(
                16,
                approved_for_ten=True,
                approved_for_eleven=True,
                approved_for_twelve=True,
                approved_for_thirteen=True,
                approved_for_fourteen=True,
                approved_for_fifteen=True,
                approved_for_sixteen=True,
            )
        lessons = generate_lessons(
            16,
            approved_for_ten=True,
            approved_for_eleven=True,
            approved_for_twelve=True,
            approved_for_thirteen=True,
            approved_for_fourteen=True,
            approved_for_fifteen=True,
            approved_for_sixteen=True,
            lesson_sixteen_preview=True,
        )
        self.assertEqual([lesson.number for lesson in lessons], list(range(1, 17)))
        self.assertEqual(len(lessons[-1].vocabulary), 25)
        self.assertEqual(len(lessons[-1].sentences), 60)
        self.assertEqual(len(lessons[-1].dialogue), 16)
        self.assertIsNotNone(lessons[-1].story)
        self.assertEqual(len(lessons[-1].story.lines), 20)
        self.assertTrue(validate_lessons(lessons).passed)

    def test_lesson_sixteen_sentences_use_assumed_dates_and_cover_new_items(self) -> None:
        lesson = generate_lessons(
            16,
            approved_for_ten=True,
            approved_for_eleven=True,
            approved_for_twelve=True,
            approved_for_thirteen=True,
            approved_for_fourteen=True,
            approved_for_fifteen=True,
            approved_for_sixteen=True,
            lesson_sixteen_preview=True,
        )[-1]
        chinese_lines = [line.chinese for line in lesson.sentences]
        self.assertEqual(len(chinese_lines), len(set(chinese_lines)))
        self.assertTrue(any("星期一" in line for line in chinese_lines))
        self.assertTrue(any("周三" in line for line in chinese_lines))

        starts = Counter(line[:2] for line in chinese_lines)
        self.assertGreaterEqual(len(starts), 25)
        self.assertLessEqual(max(starts.values()), 5)

        sentence_text = "".join(chinese_lines)
        missing_items = [item.chinese for item in lesson.vocabulary if item.chinese not in sentence_text]
        self.assertEqual(missing_items, [])

    def test_lesson_seventeen_preview_includes_story_and_dialogue(self) -> None:
        with self.assertRaises(PermissionError):
            generate_lessons(
                17,
                approved_for_ten=True,
                approved_for_eleven=True,
                approved_for_twelve=True,
                approved_for_thirteen=True,
                approved_for_fourteen=True,
                approved_for_fifteen=True,
                approved_for_sixteen=True,
                approved_for_seventeen=True,
                lesson_sixteen_preview=True,
            )
        lessons = generate_lessons(
            17,
            approved_for_ten=True,
            approved_for_eleven=True,
            approved_for_twelve=True,
            approved_for_thirteen=True,
            approved_for_fourteen=True,
            approved_for_fifteen=True,
            approved_for_sixteen=True,
            approved_for_seventeen=True,
            lesson_sixteen_preview=True,
            lesson_seventeen_preview=True,
        )
        self.assertEqual([lesson.number for lesson in lessons], list(range(1, 18)))
        self.assertEqual(len(lessons[-1].vocabulary), 25)
        self.assertEqual(len(lessons[-1].sentences), 60)
        self.assertEqual(len(lessons[-1].dialogue), 16)
        self.assertIsNotNone(lessons[-1].story)
        self.assertEqual(len(lessons[-1].story.lines), 20)
        self.assertTrue(validate_lessons(lessons).passed)

    def test_lesson_seventeen_sentences_are_novel_and_cover_new_items(self) -> None:
        lesson = generate_lessons(
            17,
            approved_for_ten=True,
            approved_for_eleven=True,
            approved_for_twelve=True,
            approved_for_thirteen=True,
            approved_for_fourteen=True,
            approved_for_fifteen=True,
            approved_for_sixteen=True,
            approved_for_seventeen=True,
            lesson_sixteen_preview=True,
            lesson_seventeen_preview=True,
        )[-1]
        chinese_lines = [line.chinese for line in lesson.sentences]
        self.assertEqual(len(chinese_lines), len(set(chinese_lines)))
        self.assertTrue(any("昨天" in line for line in chinese_lines))
        self.assertTrue(any("了" in line for line in chinese_lines))

        starts = Counter(line[:2] for line in chinese_lines)
        self.assertGreaterEqual(len(starts), 25)
        self.assertLessEqual(max(starts.values()), 5)

        sentence_text = "".join(chinese_lines)
        missing_items = [item.chinese for item in lesson.vocabulary if item.chinese not in sentence_text]
        self.assertEqual(missing_items, [])

    def test_lesson_eighteen_preview_includes_story_and_dialogue(self) -> None:
        with self.assertRaises(PermissionError):
            generate_lessons(
                18,
                approved_for_ten=True,
                approved_for_eleven=True,
                approved_for_twelve=True,
                approved_for_thirteen=True,
                approved_for_fourteen=True,
                approved_for_fifteen=True,
                approved_for_sixteen=True,
                approved_for_seventeen=True,
                approved_for_eighteen=True,
                lesson_sixteen_preview=True,
                lesson_seventeen_preview=True,
            )
        lessons = generate_lessons(
            18,
            approved_for_ten=True,
            approved_for_eleven=True,
            approved_for_twelve=True,
            approved_for_thirteen=True,
            approved_for_fourteen=True,
            approved_for_fifteen=True,
            approved_for_sixteen=True,
            approved_for_seventeen=True,
            approved_for_eighteen=True,
            lesson_sixteen_preview=True,
            lesson_seventeen_preview=True,
            lesson_eighteen_preview=True,
        )
        self.assertEqual([lesson.number for lesson in lessons], list(range(1, 19)))
        self.assertEqual(len(lessons[-1].vocabulary), 25)
        self.assertEqual(len(lessons[-1].sentences), 60)
        self.assertEqual(len(lessons[-1].dialogue), 16)
        self.assertIsNotNone(lessons[-1].story)
        self.assertEqual(len(lessons[-1].story.lines), 20)
        self.assertTrue(validate_lessons(lessons).passed)

    def test_lesson_eighteen_sentences_are_novel_and_cover_new_items(self) -> None:
        lesson = generate_lessons(
            18,
            approved_for_ten=True,
            approved_for_eleven=True,
            approved_for_twelve=True,
            approved_for_thirteen=True,
            approved_for_fourteen=True,
            approved_for_fifteen=True,
            approved_for_sixteen=True,
            approved_for_seventeen=True,
            approved_for_eighteen=True,
            lesson_sixteen_preview=True,
            lesson_seventeen_preview=True,
            lesson_eighteen_preview=True,
        )[-1]
        chinese_lines = [line.chinese for line in lesson.sentences]
        self.assertEqual(len(chinese_lines), len(set(chinese_lines)))
        self.assertTrue(any("下周" in line for line in chinese_lines))
        self.assertTrue(any("会" in line or "要" in line for line in chinese_lines))

        starts = Counter(line[:2] for line in chinese_lines)
        self.assertGreaterEqual(len(starts), 25)
        self.assertLessEqual(max(starts.values()), 5)

        sentence_text = "".join(chinese_lines)
        missing_items = [item.chinese for item in lesson.vocabulary if item.chinese not in sentence_text]
        self.assertEqual(missing_items, [])

    def test_lesson_nineteen_preview_includes_story_and_dialogue(self) -> None:
        with self.assertRaises(PermissionError):
            generate_lessons(
                19,
                approved_for_ten=True,
                approved_for_eleven=True,
                approved_for_twelve=True,
                approved_for_thirteen=True,
                approved_for_fourteen=True,
                approved_for_fifteen=True,
                approved_for_sixteen=True,
                approved_for_seventeen=True,
                approved_for_eighteen=True,
                approved_for_nineteen=True,
                lesson_sixteen_preview=True,
                lesson_seventeen_preview=True,
                lesson_eighteen_preview=True,
            )
        lessons = generate_lessons(
            19,
            approved_for_ten=True,
            approved_for_eleven=True,
            approved_for_twelve=True,
            approved_for_thirteen=True,
            approved_for_fourteen=True,
            approved_for_fifteen=True,
            approved_for_sixteen=True,
            approved_for_seventeen=True,
            approved_for_eighteen=True,
            approved_for_nineteen=True,
            lesson_sixteen_preview=True,
            lesson_seventeen_preview=True,
            lesson_eighteen_preview=True,
            lesson_nineteen_preview=True,
        )
        self.assertEqual([lesson.number for lesson in lessons], list(range(1, 20)))
        self.assertEqual(len(lessons[-1].vocabulary), 25)
        self.assertEqual(len(lessons[-1].sentences), 60)
        self.assertEqual(len(lessons[-1].dialogue), 16)
        self.assertIsNotNone(lessons[-1].story)
        self.assertEqual(len(lessons[-1].story.lines), 20)
        self.assertTrue(validate_lessons(lessons).passed)

    def test_lesson_nineteen_sentences_are_novel_and_cover_new_items(self) -> None:
        lesson = generate_lessons(
            19,
            approved_for_ten=True,
            approved_for_eleven=True,
            approved_for_twelve=True,
            approved_for_thirteen=True,
            approved_for_fourteen=True,
            approved_for_fifteen=True,
            approved_for_sixteen=True,
            approved_for_seventeen=True,
            approved_for_eighteen=True,
            approved_for_nineteen=True,
            lesson_sixteen_preview=True,
            lesson_seventeen_preview=True,
            lesson_eighteen_preview=True,
            lesson_nineteen_preview=True,
        )[-1]
        chinese_lines = [line.chinese for line in lesson.sentences]
        self.assertEqual(len(chinese_lines), len(set(chinese_lines)))
        self.assertTrue(any("去过" in line for line in chinese_lines))
        self.assertTrue(any("从来没" in line for line in chinese_lines))
        self.assertTrue(any("火锅" in line for line in chinese_lines))

        starts = Counter(line[:2] for line in chinese_lines)
        self.assertGreaterEqual(len(starts), 25)
        self.assertLessEqual(max(starts.values()), 5)

        sentence_text = "".join(chinese_lines)
        missing_items = [item.chinese for item in lesson.vocabulary if item.chinese not in sentence_text]
        self.assertEqual(missing_items, [])


if __name__ == "__main__":
    unittest.main()
