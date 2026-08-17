const sections = [
  ["words", "Words"],
  ["sentences", "Sentences"],
  ["stories", "Stories"],
  ["dialogues", "Dialogues"],
  ["revision", "Revision"],
  ["voiceLab", "Voice Lab"],
];

const REVISION_SENTENCE_COUNT = 60;
const DEFAULT_MANDARIN_VOICE = "cedar";

const state = {
  course: null,
  lessonIndex: 0,
  section: "words",
  queue: [],
  queueIndex: 0,
  activeItem: null,
  activeRepeat: 0,
  activePhase: "mandarin",
  currentButton: null,
  isAdvancing: false,
  excludedItemIds: new Set(),
  revealedReadingItemIds: new Set(),
  randomItemOrders: new Map(),
  revisionItems: [],
};

const els = {
  lessonTabs: document.querySelector("#lessonTabs"),
  courseTitle: document.querySelector("#courseTitle"),
  sectionTabs: document.querySelector("#sectionTabs"),
  lessonNumber: document.querySelector("#lessonNumber"),
  lessonTitle: document.querySelector("#lessonTitle"),
  lessonGoal: document.querySelector("#lessonGoal"),
  contentList: document.querySelector("#contentList"),
  status: document.querySelector("#playerStatus"),
  playAll: document.querySelector("#playAllButton"),
  selectAll: document.querySelector("#selectAllLines"),
  readingMode: document.querySelector("#readingMode"),
  randomOrder: document.querySelector("#randomOrder"),
  stop: document.querySelector("#stopButton"),
  voice: document.querySelector("#voiceSelect"),
  repeat: document.querySelector("#repeatSelect"),
  wait: document.querySelector("#waitSelect"),
  englishAfter: document.querySelector("#englishAfter"),
  loopCurrent: document.querySelector("#loopCurrent"),
  loopSection: document.querySelector("#loopSection"),
  speed: document.querySelector("#speedSelect"),
  audio: document.querySelector("#audioPlayer"),
};

function currentLesson() {
  return state.course.lessons[state.lessonIndex];
}

function currentItems() {
  if (state.section === "revision") {
    if (!state.revisionItems.length) {
      randomizeRevisionItems();
    }
    return state.revisionItems;
  }
  if (state.section === "voiceLab") {
    return (state.course.voiceLab?.samples || []).flatMap((sample) =>
      sample.variants.map((variant) => ({
        id: `${sample.id}-${variant.mode}-${variant.voice}`,
        chinese: sample.chinese,
        naturalEnglish: sample.naturalEnglish,
        audio: variant.audio,
      }))
    );
  }
  return currentLesson().sections[state.section] || [];
}

function allSentenceItems() {
  return state.course.lessons.flatMap((lesson) =>
    (lesson.sections.sentences || []).map((item) => ({
      ...item,
      id: `revision-${item.id}`,
      sourceId: item.id,
      sourceLesson: lesson.number,
      sourceTitle: lesson.title,
      index: `L${lesson.number}.${String(item.index).padStart(2, "0")}`,
    }))
  );
}

function currentOrderKey() {
  return `${state.lessonIndex}:${state.section}`;
}

function isItemSelected(item) {
  return !state.excludedItemIds.has(item.id);
}

function setItemSelected(item, selected) {
  if (selected) {
    state.excludedItemIds.delete(item.id);
    return;
  }
  state.excludedItemIds.add(item.id);
}

function shuffledItems(items) {
  const shuffled = [...items];
  for (let index = shuffled.length - 1; index > 0; index -= 1) {
    const swapIndex = Math.floor(Math.random() * (index + 1));
    [shuffled[index], shuffled[swapIndex]] = [shuffled[swapIndex], shuffled[index]];
  }
  return shuffled;
}

function randomizeCurrentItems() {
  if (state.section === "revision") {
    randomizeRevisionItems();
    return;
  }
  state.randomItemOrders.set(currentOrderKey(), shuffledItems(currentItems()).map((item) => item.id));
}

function randomizeRevisionItems() {
  [...state.excludedItemIds]
    .filter((id) => id.startsWith("revision-"))
    .forEach((id) => state.excludedItemIds.delete(id));
  state.revealedReadingItemIds.clear();
  state.revisionItems = shuffledItems(allSentenceItems()).slice(0, REVISION_SENTENCE_COUNT);
}

function supportsReadingMode() {
  return state.section === "words" || state.section === "sentences" || state.section === "revision";
}

function supportsRandomOrder() {
  return state.section === "words" || state.section === "sentences" || state.section === "revision";
}

function isReadingModeActive() {
  return supportsReadingMode() && els.readingMode.checked;
}

function isRandomOrderActive() {
  return supportsRandomOrder() && els.randomOrder.checked;
}

function orderedCurrentItems() {
  const items = currentItems();
  if (state.section === "revision") {
    return items;
  }
  if (!isRandomOrderActive()) {
    return items;
  }
  const key = currentOrderKey();
  const itemById = new Map(items.map((item) => [item.id, item]));
  let order = state.randomItemOrders.get(key);
  if (!order || order.length !== items.length || order.some((id) => !itemById.has(id))) {
    randomizeCurrentItems();
    order = state.randomItemOrders.get(key);
  }
  return order.map((id) => itemById.get(id)).filter(Boolean);
}

function selectedCurrentItems() {
  return orderedCurrentItems().filter(isItemSelected);
}

function isReadingItemRevealed(item) {
  return state.revealedReadingItemIds.has(item.id);
}

function setStatus(message) {
  els.status.textContent = message;
}

function audioPath(item) {
  if (state.activePhase === "english" && item.englishAudio) {
    return encodeURI(item.englishAudio);
  }
  if (item.audioByVoice && els.voice.value) {
    if (els.voice.value === "random") {
      const voices = Object.keys(item.audioByVoice);
      const voice = voices[Math.floor(Math.random() * voices.length)];
      return encodeURI(item.audioByVoice[voice]);
    }
    if (item.audioByVoice[els.voice.value]) {
      return encodeURI(item.audioByVoice[els.voice.value]);
    }
  }
  return encodeURI(item.audio);
}

function clearActiveButton() {
  if (state.currentButton) {
    state.currentButton.classList.remove("active");
    state.currentButton.closest(".line-item, .voice-lab-row")?.classList.remove("active-row");
    state.currentButton = null;
  }
}

function stopPlayback() {
  els.audio.pause();
  window.speechSynthesis?.cancel();
  els.audio.removeAttribute("src");
  els.audio.load();
  state.queue = [];
  state.queueIndex = 0;
  state.activeItem = null;
  state.activeRepeat = 0;
  state.activePhase = "mandarin";
  state.isAdvancing = false;
  clearActiveButton();
  setStatus("Stopped");
}

function playItem(item, button = null) {
  clearActiveButton();
  if (button) {
    button.classList.add("active");
    button.closest(".line-item, .voice-lab-row")?.classList.add("active-row");
    state.currentButton = button;
    button.scrollIntoView({ behavior: "smooth", block: "center" });
  }
  window.speechSynthesis?.cancel();
  state.activeItem = item;
  state.activeRepeat = 1;
  state.activePhase = "mandarin";
  els.audio.playbackRate = Number(els.speed.value);
  els.audio.src = audioPath(item);
  els.audio.play().then(() => {
    setStatus(`Playing ${item.chinese} (${state.activeRepeat}/${repeatCount()})`);
  }).catch(() => {
    clearActiveButton();
    setStatus("Audio file not found yet. Generate audio, then refresh.");
  });
}

function playQueue(items) {
  if (!items.length) {
    setStatus("No selected lines in this section.");
    return;
  }
  state.queue = items;
  state.queueIndex = 0;
  playItem(state.queue[0], document.querySelector(`[data-audio-id="${state.queue[0].id}"]`));
}

function repeatCount() {
  return Number(els.repeat.value);
}

function waitMs() {
  return Number(els.wait.value);
}

function waitBetweenSteps() {
  return new Promise((resolve) => {
    window.setTimeout(resolve, waitMs());
  });
}

function shouldSpeakEnglish(item) {
  return Boolean(
    els.englishAfter.checked
    && item?.naturalEnglish
    && item?.englishAudio
    && state.section !== "voiceLab"
  );
}

function playEnglish(item) {
  return new Promise((resolve) => {
    if (!shouldSpeakEnglish(item)) {
      resolve();
      return;
    }
    setStatus(`English: ${item.naturalEnglish}`);
    state.activePhase = "english";
    els.audio.playbackRate = 1;
    els.audio.src = audioPath(item);
    const cleanup = () => {
      els.audio.removeEventListener("ended", onEnded);
      els.audio.removeEventListener("error", onError);
      state.activePhase = "mandarin";
      resolve();
    };
    const onEnded = cleanup;
    const onError = cleanup;
    els.audio.addEventListener("ended", onEnded);
    els.audio.addEventListener("error", onError);
    els.audio.play().catch(cleanup);
  });
}

function playCurrentRepeat() {
  if (!state.activeItem) {
    return;
  }
  els.audio.currentTime = 0;
  els.audio.playbackRate = Number(els.speed.value);
  els.audio.play().then(() => {
    setStatus(`Playing ${state.activeItem.chinese} (${state.activeRepeat}/${repeatCount()})`);
  }).catch(() => {
    clearActiveButton();
    setStatus("Audio file not found yet. Generate audio, then refresh.");
  });
}

async function finishCurrentItem() {
  if (state.isAdvancing) {
    return;
  }
  state.isAdvancing = true;
  const item = state.activeItem;
  await waitBetweenSteps();
  await playEnglish(item);
  state.isAdvancing = false;

  if (els.loopCurrent.checked && item) {
    state.activeRepeat = 1;
    playCurrentRepeat();
    return;
  }
  if (!state.queue.length) {
    clearActiveButton();
    setStatus("Finished");
    return;
  }
  state.queueIndex += 1;
  if (state.queueIndex >= state.queue.length) {
    if (!els.loopSection.checked) {
      state.queue = [];
      state.queueIndex = 0;
      clearActiveButton();
      setStatus("Finished section");
      return;
    }
    state.queueIndex = 0;
  }
  const next = state.queue[state.queueIndex];
  playItem(next, document.querySelector(`[data-audio-id="${next.id}"]`));
}

function renderLessonTabs() {
  els.lessonTabs.innerHTML = "";
  state.course.lessons.forEach((lesson, index) => {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = `Lesson ${lesson.number}`;
    button.setAttribute("aria-current", index === state.lessonIndex ? "true" : "false");
    button.addEventListener("click", () => {
      stopPlayback();
      state.lessonIndex = index;
      render();
    });
    els.lessonTabs.append(button);
  });
}

function renderSectionTabs() {
  [...els.sectionTabs.querySelectorAll("button")].forEach((button) => {
    const selected = button.dataset.section === state.section;
    button.setAttribute("aria-selected", selected ? "true" : "false");
    button.onclick = () => {
      stopPlayback();
      state.section = button.dataset.section;
      if (state.section === "revision") {
        randomizeRevisionItems();
      }
      render();
    };
  });
}

function renderVoiceOptions() {
  const voices = state.course.metadata?.production_voices || ["marin"];
  const previous =
    els.voice.value ||
    (voices.includes(DEFAULT_MANDARIN_VOICE) ? DEFAULT_MANDARIN_VOICE : voices[0]);
  els.voice.innerHTML = "";
  const randomOption = document.createElement("option");
  randomOption.value = "random";
  randomOption.textContent = "random";
  randomOption.selected = previous === "random";
  els.voice.append(randomOption);
  voices.forEach((voice) => {
    const option = document.createElement("option");
    option.value = voice;
    option.textContent = voice;
    if (voice === previous) {
      option.selected = true;
    }
    els.voice.append(option);
  });
}

function lineDetails(item) {
  const parts = [];
  if (item.sourceLesson) {
    parts.push(`Lesson ${item.sourceLesson}: ${item.sourceTitle}`);
  }
  if (item.pronunciationGuide) {
    parts.push(item.pronunciationGuide);
  }
  if (item.grammarNote) {
    parts.push(item.grammarNote);
  }
  return parts.join(" · ");
}

function renderBreakdown(item) {
  if (!Array.isArray(item.breakdown) || !item.breakdown.length) {
    return null;
  }
  const breakdown = document.createElement("div");
  breakdown.className = "breakdown";
  item.breakdown.forEach((part) => {
    const row = document.createElement("div");
    row.className = "breakdown-row";

    const chinese = document.createElement("span");
    chinese.className = "breakdown-chinese";
    chinese.textContent = part.chinese;

    const equals = document.createElement("span");
    equals.className = "breakdown-equals";
    equals.textContent = "=";

    const english = document.createElement("span");
    english.className = "breakdown-english";
    english.textContent = part.english;

    row.append(chinese, equals, english);
    breakdown.append(row);
  });
  return breakdown;
}

function renderItems() {
  if (state.section === "voiceLab") {
    renderVoiceLab();
    return;
  }
  const items = orderedCurrentItems();
  els.contentList.innerHTML = "";
  if (!items.length) {
    const empty = document.createElement("div");
    empty.className = "empty-state";
    empty.textContent = (state.section === "stories" || state.section === "dialogues") && currentLesson().number <= 5
      ? "This section begins in Lesson 6. Earlier lessons intentionally focus on controlled words and sentences."
      : "No content is available in this section.";
    els.contentList.append(empty);
    return;
  }
  items.forEach((item) => {
    const row = document.createElement("article");
    row.className = "line-item";
    row.dataset.itemId = item.id;

    const index = document.createElement("div");
    index.className = "line-index";
    index.textContent = String(item.index).padStart(2, "0");

    const text = document.createElement("div");
    text.className = "line-text";
    const chinese = document.createElement("p");
    chinese.className = "chinese";
    chinese.textContent = item.speaker ? `${item.speaker}: ${item.chinese}` : item.chinese;

    const pinyin = document.createElement("p");
    pinyin.className = "pinyin";
    pinyin.textContent = item.pinyin;

    const english = document.createElement("p");
    english.className = "english";
    english.textContent = item.naturalEnglish;

    const detailsText = lineDetails(item);
    const readingDetails = document.createElement("div");
    readingDetails.className = "reading-details";
    readingDetails.append(pinyin, english);
    if (detailsText) {
      const details = document.createElement("p");
      details.className = "details";
      details.textContent = detailsText;
      readingDetails.append(details);
    }
    text.append(chinese, readingDetails);
    const breakdown = renderBreakdown(item);
    let breakdownPanel = null;
    if (breakdown) {
      row.classList.add("has-breakdown");
      breakdownPanel = document.createElement("div");
      breakdownPanel.className = "breakdown-panel";
      breakdownPanel.append(breakdown);
    }

    const play = document.createElement("button");
    play.type = "button";
    play.className = "play-button";
    play.dataset.audioId = item.id;
    play.textContent = "Play";
    play.addEventListener("click", (event) => {
      event.stopPropagation();
      state.queue = [];
      playItem(item, play);
    });

    const readingActive = isReadingModeActive();
    const revealed = isReadingItemRevealed(item);
    const toggleSelection = () => {
      setItemSelected(item, !isItemSelected(item));
      row.classList.toggle("skipped-row", !isItemSelected(item));
      row.setAttribute("aria-selected", String(isItemSelected(item)));
      updateSelectAllState();
      updateReadyStatus();
    };
    const toggleReadingReveal = () => {
      if (!isReadingModeActive()) {
        return;
      }
      if (isReadingItemRevealed(item)) {
        state.revealedReadingItemIds.delete(item.id);
      } else {
        state.revealedReadingItemIds.clear();
        state.revealedReadingItemIds.add(item.id);
      }
      renderItems();
      updateReadyStatus();
    };
    row.addEventListener("click", () => {
      if (isReadingModeActive()) {
        toggleReadingReveal();
        return;
      }
      toggleSelection();
    });
    row.addEventListener("keydown", (event) => {
      if (event.key !== "Enter" && event.key !== " ") {
        return;
      }
      event.preventDefault();
      if (isReadingModeActive()) {
        toggleReadingReveal();
        return;
      }
      toggleSelection();
    });
    row.classList.toggle("reading-row", readingActive);
    row.classList.toggle("reading-revealed", !readingActive || revealed);
    row.classList.toggle("selectable-row", !readingActive);
    row.classList.toggle("skipped-row", !isItemSelected(item));
    row.tabIndex = 0;
    row.setAttribute("aria-expanded", readingActive ? String(revealed) : "true");
    row.setAttribute("aria-selected", String(isItemSelected(item)));
    if (breakdownPanel) {
      row.append(index, text, breakdownPanel, play);
    } else {
      row.append(index, text, play);
    }
    els.contentList.append(row);
  });
  updateSelectAllState();
}

function renderVoiceLab() {
  els.contentList.innerHTML = "";
  const lab = state.course.voiceLab;
  if (!lab || !lab.samples?.length) {
    const empty = document.createElement("div");
    empty.className = "empty-state";
    empty.textContent = "No voice lab samples are available yet.";
    els.contentList.append(empty);
    return;
  }
  lab.samples.forEach((sample) => {
    const group = document.createElement("article");
    group.className = "voice-lab";

    const header = document.createElement("div");
    header.className = "voice-lab-header";
    const chinese = document.createElement("p");
    chinese.className = "chinese";
    chinese.textContent = sample.chinese;
    const pinyin = document.createElement("p");
    pinyin.className = "pinyin";
    pinyin.textContent = sample.pinyin;
    const english = document.createElement("p");
    english.className = "english";
    english.textContent = sample.naturalEnglish;
    header.append(chinese, pinyin, english);
    group.append(header);

    lab.modes.forEach((mode) => {
      const row = document.createElement("div");
      row.className = "voice-lab-row";
      const modeCell = document.createElement("div");
      modeCell.className = "voice-lab-mode";
      const modeName = document.createElement("strong");
      modeName.textContent = mode.mode.replaceAll("_", " ");
      const purpose = document.createElement("span");
      purpose.textContent = mode.purpose;
      modeCell.append(modeName, purpose);

      const buttons = document.createElement("div");
      buttons.className = "voice-lab-buttons";
      sample.variants
        .filter((variant) => variant.mode === mode.mode)
        .forEach((variant) => {
          const play = document.createElement("button");
          play.type = "button";
          play.className = "play-button";
          play.dataset.audioId = `${sample.id}-${variant.mode}-${variant.voice}`;
          play.textContent = variant.voice;
          play.title = variant.instruction;
          play.addEventListener("click", () => {
            state.queue = [];
            playItem(
              {
                id: play.dataset.audioId,
                chinese: `${sample.chinese} (${variant.voice}, ${variant.mode})`,
                naturalEnglish: sample.naturalEnglish,
                audio: variant.audio,
              },
              play,
            );
          });
          buttons.append(play);
        });
      row.append(modeCell, buttons);
      group.append(row);
    });

    els.contentList.append(group);
  });
}

function renderSummary() {
  const lesson = currentLesson();
  const generatedLessons = state.course.metadata?.generated_lessons || state.course.lessons.map((item) => item.number);
  const firstLesson = Math.min(...generatedLessons);
  const lastLesson = Math.max(...generatedLessons);
  els.courseTitle.textContent = `Lessons ${firstLesson}-${lastLesson} Player`;
  els.lessonNumber.textContent = `Lesson ${lesson.number}`;
  els.lessonTitle.textContent = lesson.title;
  els.lessonGoal.textContent = lesson.communicativeGoal;
}

function updateSelectAllState() {
  const items = currentItems();
  if (state.section === "voiceLab" || !items.length) {
    els.selectAll.checked = true;
    els.selectAll.indeterminate = false;
    els.selectAll.disabled = true;
    return;
  }
  els.selectAll.disabled = false;
  const selectedCount = selectedCurrentItems().length;
  els.selectAll.checked = selectedCount === items.length;
  els.selectAll.indeterminate = selectedCount > 0 && selectedCount < items.length;
}

function updateReadingModeState() {
  const supported = supportsReadingMode();
  els.readingMode.disabled = !supported;
  els.readingMode.closest(".toggle")?.classList.toggle("control-disabled", !supported);
  if (!supported) {
    els.readingMode.checked = false;
  }
}

function updateRandomOrderState() {
  const supported = supportsRandomOrder();
  els.randomOrder.disabled = !supported;
  els.randomOrder.closest(".toggle")?.classList.toggle("control-disabled", !supported);
  if (!supported) {
    els.randomOrder.checked = false;
  } else if (state.section === "revision") {
    els.randomOrder.checked = true;
  }
}

function updateReadyStatus() {
  const items = currentItems();
  const count = items.length;
  const label = state.section === "voiceLab" ? "voice lab clips" : state.section;
  if (state.section === "voiceLab" || !count) {
    setStatus(`${count} ${label} ready`);
    return;
  }
  const selectedCount = selectedCurrentItems().length;
  setStatus(`${selectedCount}/${count} ${label} selected`);
}

function render() {
  renderLessonTabs();
  renderSectionTabs();
  renderVoiceOptions();
  renderSummary();
  updateReadingModeState();
  updateRandomOrderState();
  renderItems();
  updateSelectAllState();
  updateReadyStatus();
}

els.playAll.addEventListener("click", () => playQueue(selectedCurrentItems()));
els.selectAll.addEventListener("change", () => {
  currentItems().forEach((item) => setItemSelected(item, els.selectAll.checked));
  renderItems();
  updateReadyStatus();
});
els.readingMode.addEventListener("change", () => {
  if (!els.readingMode.checked) {
    currentItems().forEach((item) => state.revealedReadingItemIds.delete(item.id));
  }
  renderItems();
  updateReadyStatus();
});
els.randomOrder.addEventListener("change", () => {
  if (state.section === "revision") {
    els.randomOrder.checked = true;
    randomizeRevisionItems();
  } else if (els.randomOrder.checked) {
    randomizeCurrentItems();
  }
  renderItems();
  updateSelectAllState();
  updateReadyStatus();
});
els.stop.addEventListener("click", stopPlayback);
els.speed.addEventListener("change", () => {
  els.audio.playbackRate = Number(els.speed.value);
});
els.voice.addEventListener("change", () => {
  if (state.activeItem && state.activePhase === "mandarin") {
    stopPlayback();
  }
});

els.audio.addEventListener("ended", () => {
  if (state.activeItem && state.activeRepeat < repeatCount()) {
    state.activeRepeat += 1;
    waitBetweenSteps().then(playCurrentRepeat);
    return;
  }
  finishCurrentItem();
});

fetch("data/course.json", { cache: "no-store" })
  .then((response) => {
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    return response.json();
  })
  .then((course) => {
    state.course = course;
    render();
  })
  .catch(() => {
    els.contentList.innerHTML = '<div class="error-state">Course data is missing. Run the preview and site-data commands first.</div>';
    setStatus("Course data missing");
  });
