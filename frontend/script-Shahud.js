/* ── Ruhum AI — Main Script ─────────────────────────────────────────────── */

const API = window.location.protocol === "file:" ? "http://127.0.0.1:5000" : "";

// ── voice state ───────────────────────────────────────────────────────────
let voiceEnabled = false;
let voiceBusy = false;

// ── assistant avatar state ───────────────────────────────────────────────────
// ── datetime ──────────────────────────────────────────────────────────────
function updateDateTime() {
  const el = document.getElementById("datetimeDisplay");
  if (!el) return;
  const now = new Date();
  el.textContent = now.toLocaleDateString("en-US", {
    weekday: "long", year: "numeric", month: "long", day: "numeric"
  }) + "  ·  " + now.toLocaleTimeString("en-US", { hour: "2-digit", minute: "2-digit" });
}
updateDateTime();
setInterval(updateDateTime, 30000);

// ── panel navigation ───────────────────────────────────────────────────────
function showPanel(id, btn) {
  document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
  document.querySelectorAll(".nav-btn").forEach(b => b.classList.remove("active"));
  document.getElementById("panel-" + id).classList.add("active");
  if (btn) btn.classList.add("active");

  // lazy-load data panels
  if (id === "tasks")  loadTasks();
  if (id === "namaz")  loadNamaz();
  if (id === "memory") loadMemory();

  // close sidebar on mobile
  if (window.innerWidth <= 768) closeSidebar();
}

// ── sidebar ────────────────────────────────────────────────────────────────
function toggleSidebar() {
  const sb  = document.getElementById("sidebar");
  const ov  = document.getElementById("overlay");
  sb.classList.toggle("open");
  ov.classList.toggle("visible");
}
function closeSidebar() {
  document.getElementById("sidebar").classList.remove("open");
  document.getElementById("overlay").classList.remove("visible");
}

// ── server status ──────────────────────────────────────────────────────────
async function checkStatus() {
  const dot   = document.getElementById("statusDot");
  const label = document.getElementById("statusLabel");
  try {
    const r = await fetch(API + "/api/system/health", { cache: "no-store" });
    if (r.ok) {
      dot.className   = "status-dot online";
      label.textContent = "Online";
      return;
    }
    throw new Error("health check failed");
  } catch {
    dot.className   = "status-dot offline";
    label.textContent = "Offline";
  }
}
checkStatus();
setInterval(checkStatus, 15000);

// ── CHAT ───────────────────────────────────────────────────────────────────
const chatArea = () => document.getElementById("chatArea");

function appendMsg(role, text, emotion) {
  const wrap = document.createElement("div");
  wrap.className = "msg " + role;

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  wrap.appendChild(bubble);

  const meta = document.createElement("div");
  meta.className = "msg-meta";
  meta.textContent = new Date().toLocaleTimeString("en-US", { hour: "2-digit", minute: "2-digit" });
  if (emotion && emotion !== "neutral" && role === "user") {
    const tag = document.createElement("span");
    tag.className = "emotion-tag";
    tag.textContent = emotion;
    meta.appendChild(document.createTextNode("  "));
    meta.appendChild(tag);
  }
  wrap.appendChild(meta);

  chatArea().appendChild(wrap);
  chatArea().scrollTop = chatArea().scrollHeight;
  return wrap;
}

function showTyping() {
  const name = Settings.load().assistantName || "Nashra";
  const wrap = document.createElement("div");
  wrap.className = "msg ai";
  wrap.id = "typingIndicator";
  wrap.innerHTML = `<div class="typing-bubble">
    <span>${name} is thinking</span>
    <span class="dot-anim"><span></span><span></span><span></span></span>
  </div>`;
  chatArea().appendChild(wrap);
  chatArea().scrollTop = chatArea().scrollHeight;
  setAssistantState("thinking");
}
function hideTyping() {
  const el = document.getElementById("typingIndicator");
  if (el) el.remove();
  setAssistantState("idle");
}

function setAssistantState(state) {
  const avatar = document.getElementById("assistantAvatar");
  if (!avatar) return;
  avatar.classList.remove("idle", "thinking", "listening", "speaking");
  avatar.classList.add(state || "idle");
}

function showNotification(message, type = "info", timeout = 4500) {
  const panel = document.getElementById("notificationPanel");
  if (!panel) return;

  const icons = {
    success: "✅",
    error: "⚠️",
    warning: "⚠️",
    info: "ℹ️",
  };

  const item = document.createElement("div");
  item.className = `notification-item ${type}`;
  item.innerHTML = `
    <div class="notification-icon">${icons[type] || icons.info}</div>
    <div class="notification-content">
      <div class="notification-title">${type === "success" ? "Done" : type === "error" ? "Error" : type === "warning" ? "Notice" : "Heads up"}</div>
      <div class="notification-message">${message}</div>
    </div>
    <button class="notification-close" aria-label="Dismiss notification">×</button>
  `;

  item.querySelector(".notification-close").addEventListener("click", () => item.remove());
  panel.appendChild(item);
  setTimeout(() => item.remove(), timeout);
}

function clearNotifications() {
  const panel = document.getElementById("notificationPanel");
  if (!panel) return;
  panel.innerHTML = "";
}

async function sendMessage() {
  const input = document.getElementById("msgInput");
  const text  = input.value.trim();
  if (!text) return;
  input.value = "";
  input.style.height = "auto";

  appendMsg("user", text);
  showTyping();
  document.getElementById("sendBtn").disabled = true;

  try {
    const r    = await fetch(API + "/api/chat", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ message: text }),
    });
    const data = await r.json();
    hideTyping();
    appendMsg("ai", data.response || data.error, data.emotion);
  } catch (e) {
    hideTyping();
    appendMsg("ai", "⚠️ Could not reach the server. Is server.py running?");
  } finally {
    document.getElementById("sendBtn").disabled = false;
    input.focus();
  }
}

// ── voice functions ───────────────────────────────────────────────────────
async function checkVoiceStatus() {
  try {
    const r = await fetch(API + "/api/voice/status");
    const status = await r.json();
    updateVoiceUI(status);
  } catch (e) {
    console.warn("Voice status check failed:", e);
    updateVoiceUI({ voice_mode: false, stt_available: false, tts_available: false });
  }
}

function updateVoiceUI(status) {
  const toggleBtn = document.getElementById("voiceToggleBtn");
  const voiceBtn = document.getElementById("voiceBtn");
  const statusEl = document.getElementById("voiceStatus");

  voiceEnabled = status.voice_mode;
  const canEnable = status.stt_available && status.tts_available;

  if (voiceEnabled) {
    toggleBtn.textContent = "🔊";
    toggleBtn.classList.add("active");
    toggleBtn.title = "Voice mode enabled";
    voiceBtn.disabled = false;
    statusEl.textContent = "Voice mode enabled";
  } else {
    toggleBtn.textContent = "🔇";
    toggleBtn.classList.remove("active");
    toggleBtn.title = canEnable ? "Enable voice mode" : "Voice not available";
    voiceBtn.disabled = true;
    statusEl.textContent = canEnable ? "Voice available" : "Voice unavailable";
  }

  if (status.tts_speaking) {
    statusEl.textContent = "Speaking...";
    setAssistantState("speaking");
  } else if (voiceEnabled) {
    setAssistantState("idle");
  }
}

async function toggleVoice() {
  if (voiceBusy) return;

  try {
    voiceBusy = true;
    const endpoint = voiceEnabled ? "/api/voice/disable" : "/api/voice/enable";
    const r = await fetch(API + endpoint, { method: "POST" });
    const result = await r.json();

    if (voiceEnabled && result.disabled) {
      voiceEnabled = false;
    } else if (!voiceEnabled && result.enabled) {
      voiceEnabled = true;
    }

    await checkVoiceStatus();
  } catch (e) {
    console.error("Voice toggle failed:", e);
    document.getElementById("voiceStatus").textContent = "Voice toggle failed";
  } finally {
    voiceBusy = false;
  }
}

async function startVoiceInteraction() {
  if (!voiceEnabled || voiceBusy) return;

  const voiceBtn = document.getElementById("voiceBtn");
  const statusEl = document.getElementById("voiceStatus");

  try {
    voiceBusy = true;
    voiceBtn.classList.add("recording");
    statusEl.textContent = "Listening...";
    setAssistantState("listening");

    const r = await fetch(API + "/api/voice/interact", { method: "POST" });
    const result = await r.json();

    if (result.success && result.user_text && result.response) {
      statusEl.textContent = "Processing...";
      // Append the voice conversation
      appendMsg("user", result.user_text);
      appendMsg("ai", result.response);
    } else {
      statusEl.textContent = "Voice interaction failed";
      appendMsg("ai", result.response || "Voice interaction failed. Please try again.");
    }

  } catch (e) {
    console.error("Voice interaction failed:", e);
    statusEl.textContent = "Voice interaction failed";
    appendMsg("ai", "Voice interaction failed. Please try text chat.");
  } finally {
    voiceBusy = false;
    voiceBtn.classList.remove("recording");
    setTimeout(() => {
      if (!voiceBusy) checkVoiceStatus();
    }, 1000);
  }
}

// auto-resize textarea + Enter to send
document.getElementById("msgInput").addEventListener("keydown", e => {
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendMessage(); }
});
document.getElementById("msgInput").addEventListener("input", function () {
  this.style.height = "auto";
  this.style.height = Math.min(this.scrollHeight, 120) + "px";
});

// ── voice event listeners ──────────────────────────────────────────────────
document.getElementById("voiceToggleBtn").addEventListener("click", toggleVoice);
document.getElementById("voiceBtn").addEventListener("click", startVoiceInteraction);

// ── initialization ────────────────────────────────────────────────────────
checkVoiceStatus();  // Check voice status on load

// ── TASKS ──────────────────────────────────────────────────────────────────
async function loadTasks() {
  const list = document.getElementById("taskList");
  list.innerHTML = "<p style='color:var(--text-muted);font-size:13px'>Loading…</p>";
  try {
    const r     = await fetch(API + "/api/tasks");
    const tasks = await r.json();
    renderTasks(tasks);
  } catch { list.innerHTML = "<p style='color:var(--danger)'>Failed to load tasks.</p>"; }
}

function renderTasks(tasks) {
  const list = document.getElementById("taskList");
  const stats = document.getElementById("taskStats");
  
  if (!tasks.length) {
    list.innerHTML = "<p style='color:var(--text-muted);font-size:13px'>No tasks yet. Add one above!</p>";
    if (stats) stats.innerHTML = "";
    return;
  }

  // Calculate stats
  const completed = tasks.filter(t => t.completed).length;
  const byPriority = { 1: 0, 2: 0, 3: 0 };
  tasks.forEach(t => {
    if (t.priority && byPriority.hasOwnProperty(t.priority)) byPriority[t.priority]++;
  });

  // Render stats
  if (stats) {
    stats.innerHTML = `
      <div class="task-stat">
        <div class="task-stat-label">Total</div>
        <div class="task-stat-value">${tasks.length}</div>
      </div>
      <div class="task-stat">
        <div class="task-stat-label">Completed</div>
        <div class="task-stat-value">${completed}</div>
      </div>
      <div class="task-stat">
        <div class="task-stat-label">High Priority</div>
        <div class="task-stat-value">${byPriority[1]}</div>
      </div>
      <div class="task-stat">
        <div class="task-stat-label">Progress</div>
        <div class="task-stat-value">${Math.round((completed / tasks.length) * 100)}%</div>
      </div>
    `;
  }

  // Sort by priority (high first)
  const sorted = [...tasks].sort((a, b) => {
    if (a.completed && !b.completed) return 1;
    if (!a.completed && b.completed) return -1;
    const aPri = a.priority || 3;
    const bPri = b.priority || 3;
    return aPri - bPri;
  });

  list.innerHTML = sorted.map(t => {
    const priority = t.priority || 3;
    const priorityLabel = { 1: 'High', 2: 'Medium', 3: 'Low' }[priority];
    const priorityClass = { 1: 'high', 2: 'medium', 3: 'low' }[priority];
    return `
      <div class="task-card ${priorityClass} ${t.completed ? 'completed' : ''}" id="task-${t.id}">
        <input type="checkbox" class="task-checkbox" ${t.completed ? 'checked' : ''} 
               onchange="completeTask(${t.id})" title="Mark as complete">
        <div class="task-content">
          <div class="task-text">${escHtml(t.text)}</div>
          <div class="task-meta">${fmtDate(t.created_at)}${t.due_date ? ' • Due: ' + fmtDate(t.due_date) : ''}</div>
        </div>
        <span class="task-priority-badge">${priorityLabel}</span>
        <button class="task-delete" onclick="deleteTask(${t.id})" title="Delete task">✕</button>
      </div>`;
  }).join("");
}

async function addTask() {
  const inp  = document.getElementById("taskInput");
  const text = inp.value.trim();
  const priority = parseInt(document.getElementById("taskPriority").value) || 3;
  
  if (!text) return;
  inp.value = "";
  
  await fetch(API + "/api/tasks", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ task: text, priority: priority }),
  });
  
  showNotification("Task added!", "success");
  loadTasks();
}
document.getElementById("taskInput").addEventListener("keydown", e => {
  if (e.key === "Enter") addTask();
});

async function completeTask(id) {
  await fetch(API + `/api/tasks/${id}/complete`, { method: "POST" });
  loadTasks();
}
async function deleteTask(id) {
  await fetch(API + `/api/tasks/${id}`, { method: "DELETE" });
  loadTasks();
}

// ── STUDY PLANNER ──────────────────────────────────────────────────────────
async function generateStudyPlan() {
  const subject = document.getElementById("studySubject").value.trim();
  const days    = parseInt(document.getElementById("studyDays").value) || 7;
  const out     = document.getElementById("studyOutput");
  if (!subject) return;
  out.textContent = "Generating your study plan…";
  try {
    const r    = await fetch(API + "/api/study", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ subject, days }),
    });
    const data = await r.json();
    out.textContent = data.plan || data.error;
  } catch { out.textContent = "⚠️ Server error. Is server.py running?"; }
}

// ── NAMAZ ──────────────────────────────────────────────────────────────────
async function loadNamaz() {
  const out = document.getElementById("namazOutput");
  try {
    const r    = await fetch(API + "/api/namaz");
    const data = await r.json();
    let remindersHtml = "";
    if (data.reminders && data.reminders.length > 0) {
      remindersHtml = `<div class="prayer-reminders">${data.reminders.map(r => `<div class="reminder-alert">⏰ ${escHtml(r)}</div>`).join("")}</div>`;
    }
    out.innerHTML = `
      <div class="prayer-name">🕌 ${data.current_prayer}</div>
      <div class="prayer-next">Next: ${data.next_prayer} &nbsp;·&nbsp; ${data.time_to_next} &nbsp;·&nbsp; IST ${data.ist_time}</div>
      ${remindersHtml}
      <div class="quote">${escHtml(data.motivational)}</div>
      <div class="reminder-badge">📿 ${escHtml(data.daily_reminder)}</div>
    `;
  } catch { out.textContent = "Could not load prayer data."; }
}

// ── DOCUMENTS ─────────────────────────────────────────────────────────────
async function storeDoc() {
  const name    = document.getElementById("docName").value.trim();
  const content = document.getElementById("docContent").value.trim();
  if (!name || !content) return alert("Please fill in both fields.");
  const r    = await fetch(API + "/api/document", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, content }),
  });
  const data = await r.json();
  if (data.status === "saved") {
    document.getElementById("docName").value    = "";
    document.getElementById("docContent").value = "";
    alert(`Document saved! (${data.word_count} words)`);
  }
}

async function askDoc() {
  const question = document.getElementById("docQuestion").value.trim();
  const out      = document.getElementById("docAnswer");
  if (!question) return;
  out.textContent = "Searching documents…";
  const r    = await fetch(API + "/api/document/ask", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  const data = await r.json();
  out.textContent = data.answer || data.error;
}

// ── MEMORY ─────────────────────────────────────────────────────────────────
async function loadMemory() {
  const out = document.getElementById("memoryOutput");
  try {
    const r    = await fetch(API + "/api/memory");
    const data = await r.json();
    const keys = Object.keys(data);
    if (!keys.length) {
      out.innerHTML = "<p style='color:var(--text-muted);font-size:13px'>No memory stored yet. Chat with me so I can learn about you!</p>";
      return;
    }
    out.innerHTML = keys.map(k => `
      <div class="memory-card">
        <div class="mem-key">${escHtml(k)}</div>
        <div class="mem-val">${escHtml(Array.isArray(data[k]) ? data[k].join(", ") : String(data[k]))}</div>
      </div>`).join("");
  } catch { out.innerHTML = "<p style='color:var(--danger)'>Failed to load memory.</p>"; }
}

async function clearMemory() {
  if (!confirm("Clear short-term (recent conversation) memory?")) return;
  await fetch(API + "/api/memory/clear", { method: "POST" });
  alert("Short-term memory cleared.");
}

// ── HELPERS ────────────────────────────────────────────────────────────────
function escHtml(s) {
  return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
}
function fmtDate(iso) {
  try { return new Date(iso).toLocaleDateString(); } catch { return ""; }
}

// ── SETTINGS ───────────────────────────────────────────────────────────────
const Settings = {
  defaults: {
    theme: "dark",
    assistantName: "Nashra",
    memorySuggestions: true,
    productivityFeatures: true,
  },

  load() {
    const saved = localStorage.getItem("ruhumSettings");
    if (!saved) return this.defaults;
    try {
      return { ...this.defaults, ...JSON.parse(saved) };
    } catch {
      return this.defaults;
    }
  },

  save(settings) {
    localStorage.setItem("ruhumSettings", JSON.stringify(settings));
  },

  apply(settings) {
    // Apply theme
    if (settings.theme) {
      document.documentElement.setAttribute('data-theme', settings.theme);
      if (settings.theme === 'auto') {
        const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
        document.documentElement.setAttribute('data-theme', prefersDark ? 'dark' : 'light');
      }
    }

    // Apply assistant name
    if (settings.assistantName) {
      const nameEl = document.getElementById("assistantName");
      if (nameEl) nameEl.textContent = settings.assistantName;
      const titleEl = document.getElementById("pageTitle");
      if (titleEl) titleEl.textContent = `${settings.assistantName} — Personal Assistant`;
      const sidebarEl = document.getElementById("sidebarTitle");
      if (sidebarEl) sidebarEl.textContent = settings.assistantName;
      const memorySubEl = document.getElementById("memorySub");
      if (memorySubEl) memorySubEl.textContent = `What ${settings.assistantName} knows about you`;
    }
  },
};

// Load and apply settings on startup
const userSettings = Settings.load();
Settings.apply(userSettings);
initializeSettingsUI();
setAssistantState("idle");

// Apply settings to UI controls
function initializeSettingsUI() {
  const settings = Settings.load();
  document.getElementById("themeSetting").value = settings.theme;
  document.getElementById("assistantNameSetting").value = settings.assistantName;
  document.getElementById("memorySuggestionsSetting").checked = settings.memorySuggestions;
  document.getElementById("productivityFeaturesSetting").checked = settings.productivityFeatures;
}

function updateSettings() {
  const settings = {
    theme: document.getElementById("themeSetting").value,
    assistantName: document.getElementById("assistantNameSetting").value || "Nashra",
    memorySuggestions: document.getElementById("memorySuggestionsSetting").checked,
    productivityFeatures: document.getElementById("productivityFeaturesSetting").checked,
  };
  Settings.save(settings);
  Settings.apply(settings);
}

function openSettings() {
  const modal = document.getElementById("settingsModal");
  if (modal) {
    initializeSettingsUI();
    modal.classList.add("open");
  }
}

function closeSettings() {
  const modal = document.getElementById("settingsModal");
  if (modal) {
    modal.classList.remove("open");
  }
}

function clearAppData() {
  if (confirm("Clear all local app data? This cannot be undone.")) {
    localStorage.clear();
    location.reload();
  }
}

// Close settings when clicking outside
document.addEventListener("click", (e) => {
  const modal = document.getElementById("settingsModal");
  const settingsBtn = document.getElementById("settingsBtn");
  if (modal && modal.classList.contains("open")) {
    if (!modal.contains(e.target) && !settingsBtn.contains(e.target)) {
      closeSettings();
    }
  }
});

// Enhanced welcome message with assistant persona
window.addEventListener("DOMContentLoaded", () => {
  setTimeout(() => {
    const name = Settings.load().assistantName || "Nashra";
    const greeting = `As-salamu alaykum! 👋\nI'm ${name}, your personal offline assistant.\n\n` +
                     "✨ Try:\n" +
                     "• Add a task or reminder\n" +
                     "• Generate a study plan\n" +
                     "• Ask about your memory\n\n" +
                     "What would you like to do?";
    appendMsg("ai", greeting, "happy");
  }, 500);
});
