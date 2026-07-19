# Mandarin controlled-listening and speaking course generator

This project builds and audits a staged Mandarin listening/shadowing workbook
and audio-script corpus. The curriculum backbone is configuration-first:

- [`docs/course_spec.md`](docs/course_spec.md) defines the learning design.
- [`docs/codex_initial_prompt.md`](docs/codex_initial_prompt.md) preserves the reusable project bootstrap prompt.
- [`data/lesson_plan.yaml`](data/lesson_plan.yaml) defines all 60 lesson objectives.
- [`data/validation_rules.yaml`](data/validation_rules.yaml) defines rejection and warning rules.
- [`data/tts_prompts.yaml`](data/tts_prompts.yaml) defines audio-generation modes.
- [`AGENTS.md`](AGENTS.md) contains durable repository instructions.

The first review gate deliberately generated only lessons 1–3. The current
approved checkpoint generates lessons 1–6:

- 25 new words/chunks per lesson
- 60 controlled sentences per lesson
- pinyin, literal English, and natural English for every Chinese line
- no dialogues or stories before lesson 6
- 20 story lines and a 10–20 turn dialogue from lesson 6 onward
- validation before Excel export

The workbook export uses combined `Lessons`, `Vocabulary`, and `Sentences`
sheets rather than one worksheet per lesson. It also includes the future
`Stories` and `Dialogues` schemas, grammar notes, pronunciation notes, TTS
prompts, control notes, and a validation audit.

## Run the preview

```bash
PYTHONPATH=src python3 -m mandarin_workbook.cli preview
```

This writes an objective-aligned manual-review workbook and audit report to
`outputs/preview/`.

The preview command never advances beyond lesson 3.

The current approved checkpoint is deliberately gated:

```bash
PYTHONPATH=src python3 -m mandarin_workbook.cli lessons-1-6 --approved
```

The next-stage command is deliberately gated:

```bash
PYTHONPATH=src python3 -m mandarin_workbook.cli lessons-1-10 --approved
```

The flag records explicit approval. Authored content for Lessons 4–10 must
still be added before that command can complete.

## Run tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Generate audio and site preview

Credentials belong in `.env.local` or `.env`; those files are ignored by Git.
Use `.env.example` for the expected variable names.

Export the static course JSON for the GitHub Pages player:

```bash
PYTHONPATH=src python3 -m mandarin_workbook.cli site-data
```

Generate a short Mandarin voice audition set:

```bash
PYTHONPATH=src python3 generate_audio.py audition-voices
```

Generate the Lesson 1 voice/prompt validation matrix shown in the website's
Voice Lab tab:

```bash
PYTHONPATH=src python3 generate_audio.py voice-lab
```

After choosing the voice, generate audio for the current gated preview lessons:

```bash
PYTHONPATH=src python3 generate_audio.py audio --lessons 1 2 3
```

Generate the full current production set with Mandarin voice folders and
generated English translations:

```bash
PYTHONPATH=src python3 generate_audio.py audio --lessons 1 2 3 --sections vocabulary sentences --voices marin cedar nova --english
PYTHONPATH=src python3 generate_audio.py audio --lessons 4 5 6 --sections vocabulary sentences stories dialogues --voices marin cedar nova --english
```

To regenerate only the reusable sentence clips after changing the sentence
prompt:

```bash
PYTHONPATH=src python3 generate_audio.py audio --lessons 1 2 3 --sections sentences --force
```

For a small API smoke test, add `--limit 3`. Existing audio files are skipped
unless `--force` is provided.

Preview the static website locally:

```bash
python3 -m http.server 8000 --directory site
```

Then open `http://localhost:8000`. The static site is in `site/` and can be
served by GitHub Pages once the generated audio files are committed.

## Project layout

- `AGENTS.md`: durable course and development rules
- `docs/course_spec.md`: product and curriculum specification
- `data/lesson_plan.yaml`: 60-lesson objective spine
- `data/validation_rules.yaml`: machine-readable quality policy
- `data/tts_prompts.yaml`: machine-readable TTS modes
- `docs/codex_initial_prompt.md`: reusable project bootstrap prompt
- `src/mandarin_workbook/catalog.py`: controlled vocabulary for lessons 1–3
- `src/mandarin_workbook/config.py`: configuration loaders for objectives, validation, and TTS
- `src/mandarin_workbook/audio.py`: static site data and OpenAI TTS audio generation
- `src/mandarin_workbook/generator.py`: curriculum-driven staged lesson generator
- `src/mandarin_workbook/pronunciation.py`: English-friendly pronunciation bridge
- `src/mandarin_workbook/validators.py`: workbook quality gates
- `src/mandarin_workbook/pipeline.py`: preview orchestration and audit output
- `scripts/build_preview_workbook.mjs`: `.xlsx` authoring and visual previews
- `site/`: static GitHub Pages listening player
- `tests/`: validator and curriculum-backbone coverage
