const barsEl = document.getElementById("bars");
const rangeBoxEl = document.getElementById("range-box");
const progressLabel = document.getElementById("progress-label");
const accuracyLabel = document.getElementById("accuracy-label");
const promptText = document.getElementById("prompt-text");
const optionsEl = document.getElementById("options");
const explanationEl = document.getElementById("explanation");
const continueBtn = document.getElementById("continue-btn");
const completeOverlay = document.getElementById("complete-overlay");
const completeStat = document.getElementById("complete-stat");

let steps = [];
let stepIdx = 0;
let displayArray = [];
let maxValue = 1;
let correctCount = 0;
let answeredCount = 0;

function renderBars(arr, opts = {}) {
  const { highlight = [], range = null, pivotIndex = null } = opts;
  barsEl.innerHTML = "";
  arr.forEach((val, i) => {
    const col = document.createElement("div");
    col.className = "bar-col";
    if (range && (i < range[0] || i > range[1])) col.classList.add("dimmed");
    if (highlight.includes(i)) col.classList.add("active");
    if (pivotIndex === i) col.classList.add("pivot");

    const marker = document.createElement("div");
    marker.className = "bar-marker";
    marker.textContent = pivotIndex === i ? "♛" : (highlight.includes(i) ? "✦" : "");
    col.appendChild(marker);

    const value = document.createElement("div");
    value.className = "bar-value";
    value.textContent = val;
    col.appendChild(value);

    const bar = document.createElement("div");
    bar.className = "bar";
    bar.style.height = Math.max(8, (val / maxValue) * 100) + "%";
    col.appendChild(bar);

    barsEl.appendChild(col);
  });
}

function updateMeta() {
  const decisionsDone = answeredCount;
  const totalDecisions = steps.filter(s => s.kind === "decision").length;
  progressLabel.textContent = `Step ${Math.min(stepIdx + 1, steps.length)} / ${steps.length}`;
  accuracyLabel.textContent = answeredCount
    ? `Accuracy ${Math.round((correctCount / answeredCount) * 100)}% (${correctCount}/${answeredCount})`
    : "Accuracy —";
}

function showStep() {
  if (stepIdx >= steps.length) {
    finish();
    return;
  }
  const step = steps[stepIdx];
  renderBars(step.arrayBefore, {
    highlight: step.highlight || [],
    range: step.range || null,
    pivotIndex: step.pivotIndex ?? null,
  });
  updateMeta();
  explanationEl.textContent = "";
  continueBtn.style.display = "none";
  optionsEl.innerHTML = "";

  if (step.kind === "auto") {
    promptText.textContent = step.prompt;
    explanationEl.textContent = step.explanation;
    setTimeout(() => {
      displayArray = step.arrayAfter;
      stepIdx += 1;
      showStep();
    }, 1000);
    return;
  }

  // decision step
  promptText.textContent = step.prompt;
  step.options.forEach(opt => {
    const btn = document.createElement("button");
    btn.className = "option-btn";
    btn.textContent = opt.label;
    btn.addEventListener("click", () => handleAnswer(opt.value, step, btn));
    optionsEl.appendChild(btn);
  });
}

function handleAnswer(value, step, clickedBtn) {
  const buttons = [...optionsEl.querySelectorAll(".option-btn")];
  buttons.forEach(b => (b.disabled = true));

  const isCorrect = value === step.correct;
  answeredCount += 1;
  if (isCorrect) correctCount += 1;

  clickedBtn.classList.add(isCorrect ? "correct-pick" : "wrong-pick");
  if (!isCorrect) {
    const correctBtn = buttons.find((b, i) => step.options[i].value === step.correct);
    if (correctBtn) correctBtn.classList.add("reveal-correct");
  }

  explanationEl.textContent = step.explanation;
  updateMeta();
  continueBtn.style.display = "inline-block";

  continueBtn.onclick = () => {
    displayArray = step.arrayAfter;
    stepIdx += 1;
    showStep();
  };
}

function finish() {
  renderBars(displayArray, {});
  progressLabel.textContent = `Step ${steps.length} / ${steps.length}`;
  promptText.textContent = "Every value has found its place.";
  optionsEl.innerHTML = "";
  explanationEl.textContent = "";
  continueBtn.style.display = "none";

  const pct = answeredCount ? Math.round((correctCount / answeredCount) * 100) : 100;
  let stars = "★☆☆";
  if (pct >= 90) stars = "★★★";
  else if (pct >= 65) stars = "★★☆";

  completeStat.textContent = `${correctCount}/${answeredCount} correct decisions · ${pct}% accuracy · ${stars}`;
  completeOverlay.classList.add("show");
}

async function init() {
  const res = await fetch(`/api/steps/${ALGO_KEY}`);
  const data = await res.json();
  steps = data.steps;
  displayArray = data.initialArray;
  maxValue = Math.max(...data.initialArray);
  stepIdx = 0;
  correctCount = 0;
  answeredCount = 0;
  renderBars(displayArray, {});
  updateMeta();
  showStep();
}

init();
