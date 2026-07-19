# AGENTS.md — Mandarin Controlled Listening/Speaking Course Generator

This repository builds a Mandarin controlled listening/speaking course for an English-speaking beginner/intermediate learner.

The goal is not to generate a generic textbook. The goal is to generate a large, controlled Mandarin audio corpus for listening, shadowing, and speaking automaticity.

## Core course structure

Do not change these defaults unless explicitly instructed:

- Total course target: 60 lessons.
- New items per lesson: 25 Mandarin items/chunks.
- Total target vocabulary/chunks: 1,500.
- Controlled standalone sentences per lesson: 60.
- Stories begin in Lesson 6: 20 lines by default.
- Dialogues begin in Lesson 6: 10–20 alternating turns, targeting 20 where quality permits.
- Every Chinese vocabulary item, sentence, story line, and dialogue line must include:
  - Chinese characters.
  - Tone-marked pinyin.
  - English-friendly pronunciation guide.
  - Literal English where useful.
  - Natural English translation.
- Every lesson must include grammar notes and TTS instructions.

## Development workflow

Do not generate all 60 lessons first.

Use this workflow:

1. Build the generator, validators, and Excel/export pipeline.
2. Generate Lessons 1–3 only.
3. Export a preview workbook and audit report.
4. Stop for manual review.
5. Only after manual approval, generate Lessons 1–10.
6. Stop again for review before generating all 60 lessons.

## Curriculum authority

The curriculum structure comes from `docs/course_spec.md` and `data/lesson_plan.yaml`.

Codex may improve implementation details, validators, tests, and export code, but should not casually redesign the course progression, lesson goals, or validation philosophy.

## Mandarin content principles

Prioritise natural spoken Mainland Mandarin over textbook-like artificial sentences.

Useful spoken chunks count as vocabulary items. Examples:

- 我觉得 — I think / I feel.
- 可以吗 — is that okay?
- 怎么样 — how is it? / what do you think?
- 有一点 — a little bit.
- 的时候 — when...
- 你的意思是 — you mean...
- 我不是这个意思 — that is not what I mean.

Use real conversation moves repeatedly:

- 嗯，对啊，真的，没关系，等一下，我想一下，你呢，那我们...吧，其实，然后，可能，应该，还可以。

Avoid bizarre literal-combination Mandarin such as:

- 我有一个你。
- 我想去上。
- 我喜欢从。
- 做水。
- 去家 when 到家/回家 is intended.

## Content quality rules

Reject generated lines if they are:

- Single vocabulary items pretending to be full sentences.
- Duplicate or near-duplicate lines within the same lesson.
- Nonsensical or unnatural Mandarin.
- Grammatically malformed.
- Using future vocabulary not yet introduced.
- Using only Speaker A in dialogues.
- Failing A/B alternation in dialogues.
- Missing pinyin, pronunciation guide, literal English, or natural English.
- Translating too literally in the natural English column.
- Too textbook-stiff when the line is meant to be dialogue.

## Early lesson gate

Lessons 1–5 must not contain stories or dialogues. Concentrate on controlled
standalone sentences and a strong vocabulary foundation.

For Lessons 1–5, prefer:

- Simple social exchanges.
- Repetition with meaning, not repetition for its own sake.

From Lesson 6 onward, if a lesson lacks enough vocabulary for a natural
20-line story or dialogue, generate a shorter high-quality version within the
allowed range and flag it in the audit rather than filling with nonsense.

## Validation expectations

Create automated validators for at least:

- No future vocabulary.
- No duplicate lines within lesson and line type.
- No single-word standalone sentences.
- Dialogue speaker alternation.
- Required columns present.
- Required fields not empty.
- Banned awkward phrase patterns.
- Minimum diversity of sentence starts.
- No malformed English translations such as “I to drink I”.

Validators should produce a human-readable audit report.

## Export expectations

The main output should be an `.xlsx` workbook with sheets similar to:

- Overview
- Vocabulary
- Sentences
- Stories
- Dialogues
- Grammar Notes
- TTS Prompts
- Validation Audit
- Control Notes
- Pronunciation Notes

## Tone of content

The course should feel like a controlled Mandarin conversation simulator, not a school worksheet.

Themes may include:

- Introductions.
- Daily routines.
- Food, drinks, cafés, restaurants.
- Travel in China.
- Work/study.
- Relationships and dating.
- Family visits.
- Asking for help.
- Explaining feelings.
- Soft disagreement.
- Repairing misunderstandings.
- Making plans.
- Light humour and teasing.
