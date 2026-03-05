/* ── Ruhum AI — Main Script ─────────────────────────────────────────────── */

const API = "";   // same origin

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
    const r = await fetch(API + "/api/memory");
    if (r.ok) {
      dot.className   = "status-dot online";
      label.textContent = "Online";
    } else throw new Error();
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
  const wrap = document.createElement("div");
  wrap.className = "msg ai";
  wrap.id = "typingIndicator";
  wrap.innerHTML = `<div class="typing-bubble">
    <span>Ruhum is thinking</span>
    <span class="dot-anim"><span></span><span></span><span></span></span>
  </div>`;
  chatArea().appendChild(wrap);
  chatArea().scrollTop = chatArea().scrollHeight;
}
function hideTyping() {
  const el = document.getElementById("typingIndicator");
  if (el) el.remove();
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

// auto-resize textarea + Enter to send
document.getElementById("msgInput").addEventListener("keydown", e => {
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendMessage(); }
});
document.getElementById("msgInput").addEventListener("input", function () {
  this.style.height = "auto";
  this.style.height = Math.min(this.scrollHeight, 120) + "px";
});

// welcome message
setTimeout(() => {
  appendMsg("ai",
    "As-salamu alaykum! 👋\nI'm Ruhum AI, your personal offline assistant.\n" +
    "Tell me your name, ask me anything, or explore the panels on the left."
  );
}, 400);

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
  if (!tasks.length) {
    list.innerHTML = "<p style='color:var(--text-muted);font-size:13px'>No tasks yet. Add one above!</p>";
    return;
  }
  list.innerHTML = tasks.map(t => `
    <div class="task-item ${t.completed ? 'done' : ''}" id="task-${t.id}">
      <span class="task-text">${escHtml(t.text)}</span>
      <span class="task-meta">${fmtDate(t.created_at)}</span>
      ${!t.completed ? `<button onclick="completeTask(${t.id})">✓ Done</button>` : '<span style="color:var(--accent2);font-size:12px">✓</span>'}
      <button class="del-btn" onclick="deleteTask(${t.id})">✕</button>
    </div>`).join("");
}

async function addTask() {
  const inp  = document.getElementById("taskInput");
  const text = inp.value.trim();
  if (!text) return;
  inp.value = "";
  await fetch(API + "/api/tasks", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ task: text }),
  });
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
    out.innerHTML = `
      <div class="prayer-name">🕌 ${data.current_prayer}</div>
      <div class="prayer-next">Next: ${data.next_prayer} &nbsp;·&nbsp; ${data.time} &nbsp;·&nbsp; ${data.date}</div>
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
