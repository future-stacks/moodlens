// ── Config ────────────────────────────────────────────────────────────────────
// In production this is replaced by the actual EC2/domain URL via env injection
// Auto-detects environment:
// - Served via FastAPI (localhost:8000/app) → uses same origin
// - Opened as file:// or served by Live Server (localhost:5500) → route to localhost:8000
const API_BASE = (() => {
  const devHosts = ["localhost", "127.0.0.1", "::1"];
  const isFile =
    window.location.protocol === "file:" || window.location.hostname === "";
  const isDevHost =
    devHosts.includes(window.location.hostname) &&
    window.location.port &&
    window.location.port !== "8000";
  return isFile || isDevHost ? "http://localhost:8000" : window.location.origin;
})();

// ── Mood definitions (just UI metadata — content comes from backend) ───────────
const MOODS = [
  { key: "anxious", label: "😰 Anxious" },
  { key: "motivated", label: "🔥 Motivated" },
  { key: "sad", label: "🌧 Sad" },
  { key: "grateful", label: "🙏 Grateful" },
  { key: "stuck", label: "🪨 Stuck" },
  { key: "inspired", label: "✨ Inspired" },
  { key: "tired", label: "😴 Tired" },
  { key: "angry", label: "⚡ Angry" },
  { key: "hopeful", label: "🌅 Hopeful" },
  { key: "lost", label: "🧭 Lost" },
];

// ── State ─────────────────────────────────────────────────────────────────────
let activeMood = null;
let lastQuote = null;

// ── Init ──────────────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  renderMoodGrid();
  document.getElementById("customMood").addEventListener("keydown", (e) => {
    if (e.key === "Enter") triggerMood();
  });
});

function renderMoodGrid() {
  const grid = document.getElementById("moodGrid");
  MOODS.forEach(({ key, label }) => {
    const btn = document.createElement("button");
    btn.className = "mood-btn";
    btn.dataset.mood = key;
    btn.textContent = label;
    btn.addEventListener("click", () => selectMood(key));
    grid.appendChild(btn);
  });
}

// ── Mood Selection ────────────────────────────────────────────────────────────
function selectMood(mood) {
  document
    .querySelectorAll(".mood-btn")
    .forEach((b) => b.classList.remove("active"));
  const btn = document.querySelector(`.mood-btn[data-mood="${mood}"]`);
  if (btn) btn.classList.add("active");
  activeMood = mood;
  document.getElementById("customMood").value = "";
  triggerMood();
}

// ── Fetch from Backend ────────────────────────────────────────────────────────
async function triggerMood(refresh = false) {
  const customInput = document.getElementById("customMood").value.trim();
  if (customInput) {
    activeMood = customInput.toLowerCase();
    document
      .querySelectorAll(".mood-btn")
      .forEach((b) => b.classList.remove("active"));
  }
  if (!activeMood) return;

  showLoader();
  hideError();

  try {
    const res = await fetch(
      `${API_BASE}/quote/${encodeURIComponent(activeMood)}`,
    );
    if (!res.ok) throw new Error(`API error: ${res.status}`);
    const data = await res.json();
    displayResult(data);
  } catch (err) {
    showError("Couldn't reach the server. Please try again.");
    console.error(err);
    hideLoader();
  }
}

// ── Render Result ─────────────────────────────────────────────────────────────
function displayResult(data) {
  document.getElementById("moodBadge").textContent =
    `${data.emoji}  ${data.mood.charAt(0).toUpperCase() + data.mood.slice(1)}`;
  document.getElementById("quoteText").textContent = data.quote;
  document.getElementById("quoteAuthor").textContent = `— ${data.author}`;
  document.getElementById("microAction").textContent = data.micro_action;
  document.getElementById("reframe").textContent = data.reframe;
  document.getElementById("journalPrompt").textContent = data.journal;

  lastQuote = `"${data.quote}" — ${data.author}`;

  hideLoader();
  document.getElementById("resultCard").classList.add("visible");
}

// ── Helpers ───────────────────────────────────────────────────────────────────
function resetMood() {
  activeMood = null;
  lastQuote = null;
  document
    .querySelectorAll(".mood-btn")
    .forEach((b) => b.classList.remove("active"));
  document.getElementById("customMood").value = "";
  document.getElementById("resultCard").classList.remove("visible");
  hideError();
}

function copyQuote() {
  if (!lastQuote) return;
  navigator.clipboard.writeText(lastQuote).then(() => {
    const btn = document.getElementById("copyBtn");
    btn.textContent = "✓ Copied!";
    setTimeout(() => (btn.textContent = "⎘ Copy quote"), 1500);
  });
}

function showLoader() {
  document.getElementById("loader").classList.add("visible");
  document.getElementById("resultCard").classList.remove("visible");
  document.getElementById("goBtn").disabled = true;
}

function hideLoader() {
  document.getElementById("loader").classList.remove("visible");
  document.getElementById("goBtn").disabled = false;
}

function showError(msg) {
  const el = document.getElementById("errorMsg");
  el.textContent = msg;
  el.classList.add("visible");
}

function hideError() {
  document.getElementById("errorMsg").classList.remove("visible");
}
