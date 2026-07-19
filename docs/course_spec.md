# Mandarin 1,500-Item Controlled Listening & Speaking Pack — Course Specification

## Purpose

Create a controlled Mandarin learning corpus for an English-speaking learner who wants to build listening comprehension and spoken automaticity through:

1. Learning small batches of useful Mandarin words/chunks.
2. Hearing them repeatedly in controlled sentences.
3. Shadowing those sentences aloud.
4. Listening to controlled mini-stories and realistic dialogues.
5. Gradually increasing vocabulary, grammar, sentence length, naturalness, and speed.

This is not an exam-first HSK textbook. It is a listening/speaking installation system.

## Target output

A generated Excel workbook and audio-script corpus containing:

| Component | Target |
|---|---:|
| Lessons | 60 |
| New vocabulary/chunks per lesson | 25 |
| Total vocabulary/chunks | 1,500 |
| Controlled sentences per lesson | 60 |
| Total controlled sentences | 3,600 |
| Story lines | None in Lessons 1–5; 20 per lesson from Lesson 6 |
| Dialogue lines | None in Lessons 1–5; 10–20 alternating turns from Lesson 6 |

## Required workbook sheets

### Overview

Summarise the course design, counts, learning method, and how to use the pack.

### Vocabulary

Required columns:

- Lesson
- Item number
- Chinese
- Pinyin
- Pronunciation guide
- English
- Type
- Notes
- Communicative function

Vocabulary may include single words and chunks. Chunks are strongly encouraged where they support speaking automaticity.

### Sentences

Required columns:

- Lesson
- Sentence number
- Chinese
- Pinyin
- Pronunciation guide
- Literal English
- Natural English
- New items used
- Grammar note
- Communicative function
- Quality status

### Stories

Required columns:

- Lesson
- Story title
- Line number
- Chinese
- Pinyin
- Pronunciation guide
- Literal English
- Natural English
- New items used
- Grammar note
- Quality status

Stories should be coherent mini-scenes. They should not be random collections of sentences.

### Dialogues

Required columns:

- Lesson
- Dialogue title
- Line number
- Speaker
- Chinese
- Pinyin
- Pronunciation guide
- Literal English
- Natural English
- New items used
- Conversation move
- Grammar note
- Quality status

Dialogues must alternate speakers unless a deliberate exception is recorded in the audit.

### Grammar Notes

Required columns:

- Lesson
- Grammar focus
- New patterns
- Examples
- Notes for learner
- TTS/shadowing caution

### TTS Prompts

Include prompt templates for:

- Vocabulary audio.
- Clear learner sentence audio.
- Story narrator audio.
- Two-speaker dialogue audio.
- Natural-speed review audio.
- Shadowing-repeat mode.

### Validation Audit

Include machine-generated validation results.

Minimum audit checks:

- Required columns present.
- Empty required fields.
- Future vocabulary leakage.
- Duplicate lines within lesson/type.
- Single-word sentence lines.
- Banned awkward phrase patterns.
- Dialogue alternation issues.
- Unusually repetitive sentence starts.
- English translation malformed markers.

## Learning design

Each lesson has a communicative goal, not just a vocabulary list. Examples:

- Introduce yourself.
- Ask how someone is.
- Say what you want.
- Make a simple plan.
- Order food.
- Explain because/so.
- Say you do not understand.
- Clarify what someone means.
- Tell a simple memory.
- Softly disagree.

## Difficulty progression

Difficulty should increase along several axes:

1. Vocabulary size.
2. Sentence length.
3. Grammar complexity.
4. Conversational naturalness.
5. Audio speed and rhythm.
6. Narrative coherence.

Do not make all dimensions hard at once.

## Vocabulary policy

Use controlled vocabulary, but do not let the no-stray-vocabulary rule create bad Mandarin.

If a natural sentence requires a very high-frequency function word or particle, prefer introducing it explicitly as an item rather than hiding it as a stray.

Count these as legitimate items:

- Particles: 吗，呢，吧，啊，了，过.
- Chunks: 我觉得，可以吗，没关系，等一下，真的吗.
- Connectors: 因为，所以，但是，虽然，然后，其实.
- Conversation repair phrases: 我不懂，你的意思是，我不是这个意思.

## Story policy

Stories should be controlled but meaningful.

Good early story:

- A person wants tea.
- They go to a café.
- They meet a friend.
- They ask a simple question.

Bad early story:

- Random combinations of pronouns and nouns.
- Lines like “I have a you.”
- Repetition without a situation.

Lessons 1–5 do not contain stories. They establish enough vocabulary and
sentence control for coherent narrative work to begin in Lesson 6.

From Lesson 10 onward, stories should usually be 20 lines.

Every 5th lesson may be a review story using all previous vocabulary, and may be more natural and slightly longer.

## Dialogue policy

Dialogues are essential. They should train real conversation moves:

- Question → answer.
- Offer → acceptance/refusal.
- Feeling → response.
- Plan → negotiation.
- Misunderstanding → repair.
- Opinion → soft disagreement.
- Joke/tease → response.

Use Speaker A and Speaker B. Alternate unless there is a strong reason not to.

Lessons 1–5 do not contain dialogues. From Lesson 6, dialogues may begin as
simple Q&A and should become progressively more scene-like and natural.

## Pronunciation policy

For every Chinese line, include:

1. Chinese characters.
2. Tone-marked pinyin.
3. English-friendly pronunciation guide.

Pinyin is the source of truth. The English-friendly guide is only a bridge for an English speaker.

Do not feed pinyin or English pronunciation guides into TTS. TTS input should use Chinese characters.

## Audio generation policy

Use Chinese characters only as TTS input.

Generate several modes if possible:

1. Vocabulary mode: item → pause → repeat.
2. Clear learner mode: clean Mandarin, 80–85% native speed, small pauses.
3. Story mode: natural narrator, clear but not robotic.
4. Dialogue mode: two voices, realistic conversational rhythm.
5. Shadowing mode: sentence → pause → repeat → longer pause.
6. Natural review mode: native-ish rhythm, no long pauses.

## Quality target

The pack should be good enough to use for TTS and repeated listening. It does not need to be perfect native-edited material on the first pass, but it must avoid obvious nonsense, malformed translations, and broken dialogue/story generation.
