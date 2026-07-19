from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class CurriculumBackboneTests(unittest.TestCase):
    def test_all_objective_files_are_in_durable_locations(self) -> None:
        expected = (
            "AGENTS.md",
            "docs/course_spec.md",
            "data/lesson_plan.yaml",
            "data/validation_rules.yaml",
            "data/tts_prompts.yaml",
            "docs/codex_initial_prompt.md",
        )
        for relative_path in expected:
            self.assertTrue((ROOT / relative_path).is_file(), relative_path)

    def test_lesson_plan_contains_exactly_sixty_ordered_lessons(self) -> None:
        text = (ROOT / "data/lesson_plan.yaml").read_text(encoding="utf-8")
        lesson_numbers = [int(value) for value in re.findall(r"^- lesson: (\d+)$", text, re.MULTILINE)]
        self.assertEqual(lesson_numbers, list(range(1, 61)))

    def test_core_counts_and_content_gate_are_explicit(self) -> None:
        text = (ROOT / "data/lesson_plan.yaml").read_text(encoding="utf-8")
        expected_settings = (
            "new_items_per_lesson: 25",
            "controlled_sentences: 60",
            "story_lines_default: 20",
            "dialogue_lines_default: 20",
            "stories_start_lesson: 6",
            "dialogues_start_lesson: 6",
            "dialogue_lines_min: 10",
            "dialogue_lines_max: 20",
        )
        for setting in expected_settings:
            self.assertIn(setting, text)

    def test_validation_policy_includes_required_quality_gates(self) -> None:
        text = (ROOT / "data/validation_rules.yaml").read_text(encoding="utf-8")
        required_rule_ids = (
            "content_before_gate",
            "empty_required_field",
            "future_vocabulary",
            "duplicate_within_lesson",
            "duplicate_vocabulary_item",
            "compositional_vocabulary_item",
            "single_word_sentence",
            "dialogue_no_alternation",
            "malformed_english",
            "banned_phrase_pattern",
            "too_many_same_sentence_starts",
        )
        for rule_id in required_rule_ids:
            self.assertIn(f"id: {rule_id}", text)


if __name__ == "__main__":
    unittest.main()
