# Initial Codex Prompt

Build a Python project that generates a Mandarin controlled listening/speaking workbook.

Read and follow:

- `AGENTS.md`
- `docs/course_spec.md`
- `data/lesson_plan.yaml`
- `data/validation_rules.yaml`
- `data/tts_prompts.yaml`

## Goal

Create a repeatable generation pipeline, not a one-off workbook.

The final course target is:

- 60 lessons.
- 25 new Mandarin words/chunks per lesson.
- 1,500 total items/chunks.
- 60 controlled standalone sentences per lesson.
- One 20-line short story per lesson from Lesson 6.
- One 10–20 turn alternating dialogue per lesson from Lesson 6.
- Chinese characters, pinyin, English-friendly pronunciation guide, literal English, natural English, grammar notes, and TTS prompts.

## Important workflow constraint

Do **not** generate all 60 lessons initially.

First deliverable:

1. Create the project structure.
2. Implement data models.
3. Implement validators.
4. Generate only Lessons 1–3.
5. Export a preview `.xlsx` workbook.
6. Export an audit report.
7. Stop for manual review.

## Suggested project structure

```text
mandarin-course-generator/
  AGENTS.md
  README.md
  docs/
    course_spec.md
  data/
    lesson_plan.yaml
    validation_rules.yaml
    tts_prompts.yaml
    vocabulary_seed.yaml or vocabulary_seed.csv
  scripts/
    generate_vocabulary.py
    generate_sentences.py
    generate_stories.py
    generate_dialogues.py
    validate_content.py
    export_xlsx.py
    run_preview.py
  tests/
    test_validation_rules.py
    test_no_future_vocab.py
    test_dialogue_alternation.py
    test_required_columns.py
  outputs/
    preview_lessons_1_3.xlsx
    audit_lessons_1_3.md
```

You may adjust the structure if there is a better design, but preserve the functional separation between generation, validation, and export.

## Content generation rules

Generate Mandarin that is:

- Controlled by current + previous lesson vocabulary.
- Natural enough for listening/shadowing.
- Useful for conversation.
- Not textbook-stiff.
- Not nonsensical.

Useful chunks should count as vocabulary items.

Examples of good chunks:

- 我觉得
- 可以吗
- 怎么样
- 有一点
- 你的意思是
- 我不是这个意思
- 没关系
- 等一下
- 我想一下

## Validation rules

Implement validators for:

- Required sheets/columns.
- Empty required fields.
- No future vocabulary.
- Duplicate lines within lesson and line type.
- Single-word non-conversation lines.
- Dialogue speaker alternation.
- Banned awkward Mandarin phrase patterns.
- Malformed English translations.
- Too many repeated sentence starts.

Produce a human-readable audit report with failed rows and warnings.

## Quality philosophy

If a line cannot be made natural under the vocabulary constraint, do not force it.

Lessons 1–5 must not contain stories or dialogues. From Lesson 6 onward,
prefer fewer valid lines within the allowed dialogue range over filling the
lesson with bad generated content.

## Done criteria for first pass

The first pass is done when:

- Lessons 1–3 are generated.
- A preview workbook exists.
- An audit report exists.
- Tests pass.
- The audit clearly shows any warnings or failures.
- No full 60-lesson generation has been attempted yet.
