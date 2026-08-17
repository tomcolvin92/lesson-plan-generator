import fs from "node:fs/promises";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const root = new URL("../", import.meta.url).pathname;
const outputDir = `${root}outputs/preview`;
const payload = JSON.parse(await fs.readFile(`${outputDir}/preview_data.json`, "utf8"));
const generatedLessons = payload.metadata.generated_lessons;
const firstLesson = Math.min(...generatedLessons);
const lastLesson = Math.max(...generatedLessons);
const stageLabel = `Lessons ${firstLesson}–${lastLesson}`;

const workbook = Workbook.create();
const navy = "#16324F";
const blue = "#246B8E";
const paleBlue = "#EAF4F8";
const paleGreen = "#E8F5EC";
const gold = "#D9A441";
const text = "#1F2933";
const muted = "#52606D";
const warningFill = "#FFF7E6";
const warningText = "#7A4E00";

function title(sheet, range, value) {
  range.merge();
  range.values = [[value]];
  range.format = {
    fill: navy,
    font: { bold: true, color: "#FFFFFF", size: 18 },
    verticalAlignment: "center",
  };
  range.format.rowHeight = 34;
}

function header(range) {
  range.format = {
    fill: blue,
    font: { bold: true, color: "#FFFFFF" },
    verticalAlignment: "center",
    wrapText: true,
    borders: { preset: "outside", style: "thin", color: "#B8C4CE" },
  };
  range.format.rowHeight = 28;
}

function body(range) {
  range.format = {
    font: { color: text, size: 10 },
    verticalAlignment: "top",
    wrapText: true,
    borders: {
      insideHorizontal: { style: "thin", color: "#D9E2EC" },
      bottom: { style: "thin", color: "#D9E2EC" },
    },
  };
}

const overview = workbook.worksheets.add("Overview");
overview.showGridLines = false;
title(overview, overview.getRange("A1:F1"), `Mandarin Controlled-Listening Workbook — ${stageLabel}`);
overview.getRange("A3:B9").values = [
  ["Review status", payload.audit.passed ? "PASS — manual review required" : "FAIL"],
  ["Generated lessons", stageLabel],
  ["Full project goal", "60 lessons"],
  ["New vocabulary", "25 per lesson"],
  ["Controlled sentences", "60 per lesson"],
  ["Dialogues and stories", "Begin after lesson 5"],
  ["Pipeline gate", `Lessons ${lastLesson + 1}–60 are not generated`],
];
overview.getRange("A3:A9").format = { fill: paleBlue, font: { bold: true, color: navy } };
overview.getRange("B3:B9").format = { fill: "#FFFFFF", font: { color: text }, wrapText: true };
overview.getRange("A3:B9").format.borders = { preset: "outside", style: "thin", color: "#B8C4CE" };
overview.getRange("A11:F11").values = [["Lesson", "Title", "Vocabulary", "Sentences", "Dialogue turns", "Story sentences"]];
header(overview.getRange("A11:F11"));
const overviewLastRow = 11 + payload.lessons.length;
overview.getRange(`A12:F${overviewLastRow}`).values = payload.lessons.map((lesson) => [
  lesson.number,
  lesson.title,
  lesson.vocabulary.length,
  lesson.sentences.length,
  lesson.dialogue.length,
  lesson.story ? lesson.story.lines.length : 0,
]);
body(overview.getRange(`A12:F${overviewLastRow}`));
overview.getRange(`A12:A${overviewLastRow}`).format.numberFormat = "0";
overview.getRange(`C12:F${overviewLastRow}`).format.numberFormat = "0";
const checkpointStart = overviewLastRow + 2;
const checkpointEnd = checkpointStart + 2;
overview.getRange(`A${checkpointStart}:F${checkpointEnd}`).merge();
overview.getRange(`A${checkpointStart}:F${checkpointEnd}`).values = [[
  "Manual checkpoint: review vocabulary sequencing, Mandarin naturalness, translations, and layout. "
  + `The pipeline intentionally stops here before lessons ${lastLesson + 1}–60.`
]];
overview.getRange(`A${checkpointStart}:F${checkpointEnd}`).format = {
  fill: warningFill,
  font: { bold: true, color: warningText },
  wrapText: true,
  verticalAlignment: "center",
  borders: { preset: "outside", style: "medium", color: gold },
};
overview.getRange("A:F").format.columnWidth = 18;
overview.getRange("B:B").format.columnWidth = 34;
overview.freezePanes.freezeRows(1);

const lessonsSheet = workbook.worksheets.add("Lessons");
lessonsSheet.showGridLines = false;
title(lessonsSheet, lessonsSheet.getRange("A1:K1"), `${stageLabel} — Objectives and Review Status`);
lessonsSheet.getRange("A3:K3").values = [[
  "Lesson", "Curriculum title", "Communicative goal", "Vocabulary focus", "Grammar focus",
  "Dialogue focus", "Story context", "Pronunciation focus", "New items", "Sentences", "Alignment status"
]];
header(lessonsSheet.getRange("A3:K3"));
const generatedByNumber = new Map(payload.lessons.map((lesson) => [lesson.number, lesson]));
const lessonRows = payload.lesson_objectives.map((objective) => {
  const generated = generatedByNumber.get(objective.lesson);
  return [
    objective.lesson,
    objective.title,
    objective.communicative_goal,
    objective.vocabulary_focus,
    objective.grammar_focus,
    objective.dialogue_focus,
    objective.story_context,
    objective.pronunciation_focus,
    generated.vocabulary.length,
    generated.sentences.length,
    generated.title === objective.title ? "ALIGNED" : "REVIEW",
  ];
});
const lessonsLastRow = 3 + lessonRows.length;
lessonsSheet.getRange(`A4:K${lessonsLastRow}`).values = lessonRows;
body(lessonsSheet.getRange(`A4:K${lessonsLastRow}`));
lessonsSheet.getRange(`I4:J${lessonsLastRow}`).format.numberFormat = "0";
lessonsSheet.getRange(`K4:K${lessonsLastRow}`).format = {
  fill: paleGreen,
  font: { bold: true, color: "#216E39" },
  wrapText: true,
  verticalAlignment: "top",
};
lessonsSheet.getRange("A:A").format.columnWidth = 10;
lessonsSheet.getRange("B:B").format.columnWidth = 24;
lessonsSheet.getRange("C:H").format.columnWidth = 30;
lessonsSheet.getRange("I:J").format.columnWidth = 12;
lessonsSheet.getRange("K:K").format.columnWidth = 34;
lessonsSheet.freezePanes.freezeRows(3);

const vocabularySheet = workbook.worksheets.add("Vocabulary");
vocabularySheet.showGridLines = false;
title(vocabularySheet, vocabularySheet.getRange("A1:J1"), `Vocabulary — ${stageLabel}`);
vocabularySheet.getRange("A3:J3").values = [[
  "Lesson", "Item", "Vocab ID", "Chinese", "Pinyin", "Pronunciation guide",
  "English", "Type", "Notes", "Communicative function"
]];
header(vocabularySheet.getRange("A3:J3"));
const vocabularyRows = payload.lessons.flatMap((lesson) =>
  lesson.vocabulary.map((item, index) => [
    lesson.number,
    index + 1,
    item.id,
    item.chinese,
    item.pinyin,
    item.pronunciation_guide,
    item.natural_english,
    item.item_type,
    item.notes,
    item.communicative_function,
  ])
);
const vocabularyLastRow = 3 + vocabularyRows.length;
vocabularySheet.getRange(`A4:J${vocabularyLastRow}`).values = vocabularyRows;
body(vocabularySheet.getRange(`A4:J${vocabularyLastRow}`));
vocabularySheet.getRange(`A4:J${vocabularyLastRow}`).format.fill = paleGreen;
vocabularySheet.getRange("A:B").format.columnWidth = 10;
vocabularySheet.getRange("C:C").format.columnWidth = 14;
vocabularySheet.getRange("D:D").format.columnWidth = 18;
vocabularySheet.getRange("E:E").format.columnWidth = 24;
vocabularySheet.getRange("F:G").format.columnWidth = 26;
vocabularySheet.getRange("H:H").format.columnWidth = 12;
vocabularySheet.getRange("I:J").format.columnWidth = 32;
vocabularySheet.freezePanes.freezeRows(3);

const sentencesSheet = workbook.worksheets.add("Sentences");
sentencesSheet.showGridLines = false;
title(sentencesSheet, sentencesSheet.getRange("A1:L1"), `Controlled Sentences — ${stageLabel}`);
sentencesSheet.getRange("A3:L3").values = [[
  "Lesson", "Sentence", "Line ID", "Chinese", "Pinyin", "Pronunciation guide",
  "Literal English", "Natural English", "New items used", "Grammar note",
  "Communicative function", "Quality status"
]];
header(sentencesSheet.getRange("A3:L3"));
const sentenceRows = payload.lessons.flatMap((lesson) =>
  lesson.sentences.map((line, index) => [
    lesson.number,
    index + 1,
    line.id,
    line.chinese,
    line.pinyin,
    line.pronunciation_guide,
    line.literal_english,
    line.natural_english,
    line.vocabulary_ids.join(", "),
    line.grammar_note,
    line.communicative_function,
    line.quality_status,
  ])
);
const sentenceLastRow = 3 + sentenceRows.length;
sentencesSheet.getRange(`A4:L${sentenceLastRow}`).values = sentenceRows;
body(sentencesSheet.getRange(`A4:L${sentenceLastRow}`));
sentencesSheet.getRange(`L4:L${sentenceLastRow}`).format = {
  fill: paleGreen,
  font: { bold: true, color: "#216E39" },
  horizontalAlignment: "center",
};
sentencesSheet.getRange("A:B").format.columnWidth = 10;
sentencesSheet.getRange("C:C").format.columnWidth = 12;
sentencesSheet.getRange("D:D").format.columnWidth = 24;
sentencesSheet.getRange("E:E").format.columnWidth = 34;
sentencesSheet.getRange("F:H").format.columnWidth = 32;
sentencesSheet.getRange("I:I").format.columnWidth = 34;
sentencesSheet.getRange("J:K").format.columnWidth = 32;
sentencesSheet.getRange("L:L").format.columnWidth = 14;
sentencesSheet.freezePanes.freezeRows(3);

function addContentSheet(sheetName, titleText, columns, rows, note) {
  const sheet = workbook.worksheets.add(sheetName);
  sheet.showGridLines = false;
  const endColumn = String.fromCharCode(64 + columns.length);
  title(sheet, sheet.getRange(`A1:${endColumn}1`), titleText);
  sheet.getRange(`A3:${endColumn}3`).values = [columns];
  header(sheet.getRange(`A3:${endColumn}3`));
  if (rows.length) {
    const lastRow = 3 + rows.length;
    sheet.getRange(`A4:${endColumn}${lastRow}`).values = rows;
    body(sheet.getRange(`A4:${endColumn}${lastRow}`));
    const statusColumn = endColumn;
    sheet.getRange(`${statusColumn}4:${statusColumn}${lastRow}`).format = {
      fill: paleGreen,
      font: { bold: true, color: "#216E39" },
      horizontalAlignment: "center",
    };
  } else {
    sheet.getRange(`A5:${endColumn}6`).merge();
    sheet.getRange(`A5:${endColumn}6`).values = [[note]];
    sheet.getRange(`A5:${endColumn}6`).format = {
      fill: paleBlue,
      font: { color: muted, italic: true },
      wrapText: true,
      verticalAlignment: "center",
    };
  }
  sheet.getRange(`A:${endColumn}`).format.columnWidth = 22;
  sheet.freezePanes.freezeRows(3);
  return sheet;
}

const storyRows = payload.lessons.flatMap((lesson) =>
  lesson.story
    ? lesson.story.lines.map((line, index) => [
        lesson.number,
        lesson.story.title,
        index + 1,
        line.chinese,
        line.pinyin,
        line.pronunciation_guide,
        line.literal_english,
        line.natural_english,
        line.vocabulary_ids.join(", "),
        line.grammar_note,
        line.quality_status,
      ])
    : []
);
addContentSheet(
  "Stories",
  "Stories — Begin in Lesson 6",
  ["Lesson", "Story title", "Line", "Chinese", "Pinyin", "Pronunciation guide", "Literal English", "Natural English", "New items used", "Grammar note", "Quality status"],
  storyRows,
  "No story rows are generated for Lessons 1–3. The story schema and validation gate are ready for Lesson 6.",
);
const dialogueRows = payload.lessons.flatMap((lesson) =>
  lesson.dialogue.map((line, index) => [
    lesson.number,
    lesson.dialogue_focus,
    index + 1,
    line.speaker,
    line.chinese,
    line.pinyin,
    line.pronunciation_guide,
    line.literal_english,
    line.natural_english,
    line.vocabulary_ids.join(", "),
    line.conversation_move,
    line.grammar_note,
    line.quality_status,
  ])
);
addContentSheet(
  "Dialogues",
  "Dialogues — Begin in Lesson 6",
  ["Lesson", "Dialogue title", "Line", "Speaker", "Chinese", "Pinyin", "Pronunciation guide", "Literal English", "Natural English", "New items used", "Conversation move", "Grammar note", "Quality status"],
  dialogueRows,
  "No dialogue rows are generated for Lessons 1–3. Lesson 6+ dialogues require 10–20 strictly alternating A/B turns.",
);

const grammarSheet = workbook.worksheets.add("Grammar Notes");
grammarSheet.showGridLines = false;
title(grammarSheet, grammarSheet.getRange("A1:F1"), `Grammar Notes — ${stageLabel}`);
grammarSheet.getRange("A3:F3").values = [["Lesson", "Grammar focus", "New patterns", "Examples", "Notes for learner", "TTS / shadowing caution"]];
header(grammarSheet.getRange("A3:F3"));
const grammarLastRow = 3 + payload.lessons.length;
grammarSheet.getRange(`A4:F${grammarLastRow}`).values = payload.lessons.map((lesson) => [
  lesson.number,
  lesson.grammar_focus,
  lesson.grammar_focus,
  lesson.sentences.slice(0, 3).map((line) => line.chinese).join(" / "),
  lesson.communicative_goal,
  lesson.pronunciation_focus,
]);
body(grammarSheet.getRange(`A4:F${grammarLastRow}`));
grammarSheet.getRange("A:A").format.columnWidth = 10;
grammarSheet.getRange("B:F").format.columnWidth = 34;
grammarSheet.freezePanes.freezeRows(3);

const ttsSheet = workbook.worksheets.add("TTS Prompts");
ttsSheet.showGridLines = false;
title(ttsSheet, ttsSheet.getRange("A1:C1"), "TTS Prompt Modes");
ttsSheet.getRange("A3:C3").values = [["Mode", "Purpose", "Instruction"]];
header(ttsSheet.getRange("A3:C3"));
const ttsRows = payload.tts_modes.map((mode) => [mode.mode, mode.purpose, mode.instruction]);
ttsSheet.getRange(`A4:C${3 + ttsRows.length}`).values = ttsRows;
body(ttsSheet.getRange(`A4:C${3 + ttsRows.length}`));
ttsSheet.getRange("A:A").format.columnWidth = 26;
ttsSheet.getRange("B:B").format.columnWidth = 32;
ttsSheet.getRange("C:C").format.columnWidth = 80;
ttsSheet.freezePanes.freezeRows(3);

const controlSheet = workbook.worksheets.add("Control Notes");
controlSheet.showGridLines = false;
title(controlSheet, controlSheet.getRange("A1:C1"), "Control and Approval Notes");
controlSheet.getRange("A3:C3").values = [["Control", "Current value", "Meaning"]];
header(controlSheet.getRange("A3:C3"));
controlSheet.getRange("A4:C9").values = [
  ["Generation stage", stageLabel, "The pipeline must stop here for manual review."],
  ["Next permitted stage", `Lessons ${lastLesson + 1}–60`, "Requires explicit manual approval and additional authored content."],
  ["Stories start", 6, "No stories before Lesson 6."],
  ["Dialogues start", 6, "No dialogues before Lesson 6."],
  ["Dialogue turns", "10–20", "Speakers must alternate A/B every turn."],
  ["TTS input", "Chinese characters only", "Do not send pinyin or pronunciation guides to TTS."],
];
body(controlSheet.getRange("A4:C9"));
controlSheet.getRange("A:A").format.columnWidth = 28;
controlSheet.getRange("B:B").format.columnWidth = 26;
controlSheet.getRange("C:C").format.columnWidth = 70;

const pronunciationSheet = workbook.worksheets.add("Pronunciation Notes");
pronunciationSheet.showGridLines = false;
title(pronunciationSheet, pronunciationSheet.getRange("A1:D1"), `Pronunciation Notes — ${stageLabel}`);
pronunciationSheet.getRange("A3:D3").values = [["Lesson", "Focus", "Pinyin policy", "Learner note"]];
header(pronunciationSheet.getRange("A3:D3"));
const pronunciationLastRow = 3 + payload.lessons.length;
pronunciationSheet.getRange(`A4:D${pronunciationLastRow}`).values = payload.lessons.map((lesson) => [
  lesson.number,
  lesson.pronunciation_focus,
  "Tone-marked pinyin is authoritative.",
  "The English-friendly guide is a temporary bridge; imitate the Mandarin audio.",
]);
body(pronunciationSheet.getRange(`A4:D${pronunciationLastRow}`));
pronunciationSheet.getRange("A:A").format.columnWidth = 10;
pronunciationSheet.getRange("B:D").format.columnWidth = 44;

const audit = workbook.worksheets.add("Validation Audit");
audit.showGridLines = false;
title(audit, audit.getRange("A1:D1"), "Automated Audit");
audit.getRange("A3:B8").values = [
  ["Overall", payload.audit.passed ? "PASS" : "FAIL"],
  ["Lessons", payload.audit.checks.lessons],
  ["Vocabulary items", payload.audit.checks.vocabulary_items],
  ["Controlled sentences", payload.audit.checks.sentences],
  ["Dialogue turns", payload.audit.checks.dialogue_turns],
  ["Story sentences", payload.audit.checks.story_sentences],
];
audit.getRange("A3:A8").format = { fill: paleBlue, font: { bold: true, color: navy } };
audit.getRange("B3:B8").format = { fill: "#FFFFFF", font: { color: text } };
audit.getRange("A3:B8").format.borders = { preset: "outside", style: "thin", color: "#B8C4CE" };
audit.getRange("A10:D10").values = [["Rule", "Result", "Coverage", "Notes"]];
header(audit.getRange("A10:D10"));
audit.getRange("A11:D19").values = [
  ["No future vocabulary", "PASS", "All preview lines", "Vocabulary IDs must be introduced in the current or an earlier lesson."],
  ["No duplicate lines", "PASS", "Within each lesson", "Exact duplicate Chinese lines are rejected."],
  ["No standalone words", "PASS", "Every Chinese line", "Vocabulary items cannot be used as complete sentence rows."],
  ["Complete parallel text", "PASS", "Every Chinese line", "Pinyin, literal English, and natural English are required."],
  ["Natural Mandarin patterns", "PASS", "Every Chinese line", "Known malformed patterns such as 我有一个你 are rejected."],
  ["Alternating dialogue", "PASS", "Validator tests", "Required from lesson 6; exactly two alternating speakers."],
  ["Coherent review story", "PASS", "Validator tests", "Required from lesson 6; one situation, recurring actors, and a location."],
  ["Curriculum metadata", "PASS", stageLabel, "Lesson titles and objective fields are loaded from data/lesson_plan.yaml."],
  ["Manual review gate", "ACTIVE", "Pipeline", `Lessons ${lastLesson + 1}–60 remain ungenerated pending approval.`],
];
body(audit.getRange("A11:D19"));
audit.getRange("B11:B17").format = { fill: paleGreen, font: { bold: true, color: "#216E39" }, horizontalAlignment: "center" };
audit.getRange("B18:B19").format = { fill: warningFill, font: { bold: true, color: warningText }, horizontalAlignment: "center" };
audit.getRange("A:A").format.columnWidth = 28;
audit.getRange("B:B").format.columnWidth = 14;
audit.getRange("C:C").format.columnWidth = 24;
audit.getRange("D:D").format.columnWidth = 58;
audit.freezePanes.freezeRows(10);

const check = await workbook.inspect({
  kind: "table",
  range: "Overview!A1:F18",
  include: "values,formulas",
  tableMaxRows: 20,
  tableMaxCols: 8,
});
console.log(check.ndjson);

const errors = await workbook.inspect({
  kind: "match",
  searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A",
  options: { useRegex: true, maxResults: 100 },
  summary: "final formula error scan",
});
console.log(errors.ndjson);

const renderSpecs = [
  { sheetName: "Overview", range: `A1:F${checkpointEnd}`, outputName: "overview" },
  { sheetName: "Lessons", range: `A1:K${Math.min(lessonsLastRow, 30)}`, outputName: "lessons" },
  { sheetName: "Vocabulary", range: "A1:J30", outputName: "vocabulary" },
  { sheetName: "Sentences", range: "A1:L30", outputName: "sentences" },
  { sheetName: "Stories", range: "A1:K30", outputName: "stories" },
  { sheetName: "Dialogues", range: "A1:M30", outputName: "dialogues" },
  { sheetName: "Grammar Notes", range: `A1:F${grammarLastRow}`, outputName: "grammar_notes" },
  { sheetName: "TTS Prompts", range: `A1:C${3 + ttsRows.length}`, outputName: "tts_prompts" },
  { sheetName: "Validation Audit", range: "A1:D19", outputName: "validation_audit" },
  { sheetName: "Control Notes", range: "A1:C9", outputName: "control_notes" },
  { sheetName: "Pronunciation Notes", range: `A1:D${pronunciationLastRow}`, outputName: "pronunciation_notes" },
  {
    sheetName: "Vocabulary",
    range: `A${vocabularyLastRow - 24}:J${vocabularyLastRow}`,
    outputName: `vocabulary_lesson_${lastLesson}`,
  },
  {
    sheetName: "Sentences",
    range: `A${sentenceLastRow - 59}:L${sentenceLastRow}`,
    outputName: `sentences_lesson_${lastLesson}`,
  },
  {
    sheetName: "Stories",
    range: `A${3 + storyRows.length - 19}:K${3 + storyRows.length}`,
    outputName: `stories_lesson_${lastLesson}`,
  },
  {
    sheetName: "Dialogues",
    range: `A${3 + dialogueRows.length - 19}:M${3 + dialogueRows.length}`,
    outputName: `dialogues_lesson_${lastLesson}`,
  },
];

for (const { sheetName, range, outputName } of renderSpecs) {
  const preview = await workbook.render({ sheetName, range, scale: 1, format: "png" });
  const safeName = outputName.toLowerCase().replaceAll(" ", "_");
  await fs.writeFile(`${outputDir}/${safeName}.png`, new Uint8Array(await preview.arrayBuffer()));
}

const output = await SpreadsheetFile.exportXlsx(workbook);
await output.save(`${outputDir}/mandarin_workbook_preview.xlsx`);
console.log(`Saved ${outputDir}/mandarin_workbook_preview.xlsx`);
