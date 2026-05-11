/* ── Ruhum AI — Voice Module ─────────────────────────────────────────────── */
/* Speech-to-Text (recognition) + Text-to-Speech (synthesis)                 */
/* Voice ONLY activates on button press — never listens in background.       */

(function () {
  const btn  = document.getElementById("voiceBtn");
  const hint = document.getElementById("voiceHint");
  if (!btn) return;

  // ── Speech Synthesis (TTS) ────────────────────────────────────────────
  function speak(text) {
    if (!("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.rate   = 1.0;
    utter.pitch  = 1.0;
    utter.volume = 1.0;

    // prefer a natural voice
    const voices = window.speechSynthesis.getVoices();
    const pref   = voices.find(v =>
      v.lang.startsWith("en") && (v.name.includes("Natural") || v.name.includes("Google"))
    ) || voices.find(v => v.lang.startsWith("en")) || voices[0];
    if (pref) utter.voice = pref;

    window.speechSynthesis.speak(utter);
  }

  // patch appendMsg to also speak AI replies when voice mode is active
  let voiceMode = false;
  const _origAppend = window.appendMsg;
  window.appendMsg = function (role, text, emotion) {
    const node = _origAppend ? _origAppend(role, text, emotion) : undefined;
    if (role === "ai" && voiceMode && text && !text.startsWith("⚠️")) {
      speak(text.slice(0, 500)); // limit length for TTS
    }
    return node;
  };

  // ── Speech Recognition (STT) ──────────────────────────────────────────
  const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;

  if (!SpeechRecognition) {
    btn.title = "Speech recognition not supported in this browser";
    btn.style.opacity = "0.4";
    btn.onclick = () => alert("Your browser does not support speech recognition.\nTry Chrome or Edge.");
    return;
  }

  const recognition = new SpeechRecognition();
  recognition.lang        = "en-US";
  recognition.interimResults = true;
  recognition.maxAlternatives = 1;
  recognition.continuous  = false;   // single utterance per press

  let isRecording = false;
  let finalTranscript = "";

  btn.addEventListener("click", () => {
    if (isRecording) {
      recognition.stop();
      return;
    }
    finalTranscript = "";
    voiceMode = true;
    recognition.start();
  });

  recognition.onstart = () => {
    isRecording = true;
    btn.classList.add("recording");
    btn.textContent = "⏹";
    hint.textContent = "🎙 Listening… speak now";
    if (typeof setOrbState === "function") setOrbState('listening');
  };

  recognition.onresult = (e) => {
    let interim = "";
    for (let i = e.resultIndex; i < e.results.length; i++) {
      const t = e.results[i][0].transcript;
      if (e.results[i].isFinal) finalTranscript += t;
      else interim += t;
    }
    const input = document.getElementById("msgInput");
    if (input) input.value = finalTranscript || interim;
  };

  recognition.onend = () => {
    isRecording = false;
    btn.classList.remove("recording");
    btn.textContent = "🎤";
    hint.textContent = "";

    if (typeof setOrbState === "function") setOrbState('idle');

    const text = finalTranscript.trim();
    if (text) {
      const input = document.getElementById("msgInput");
      if (input) input.value = text;
      if (typeof sendMessage === "function") sendMessage();
    } else {
      hint.textContent = "No speech detected. Try again.";
      setTimeout(() => { hint.textContent = ""; }, 3000);
    }
  };

  recognition.onerror = (e) => {
    isRecording = false;
    btn.classList.remove("recording");
    btn.textContent = "🎤";

    const msgs = {
      "no-speech":        "No speech detected.",
      "not-allowed":      "Microphone access denied. Allow it in browser settings.",
      "audio-capture":    "No microphone found.",
      "network":          "Network error (offline).",
    };
    hint.textContent = msgs[e.error] || `Voice error: ${e.error}`;
    setTimeout(() => { hint.textContent = ""; }, 4000);
  };

  // load voices async (Chrome needs this)
  if (window.speechSynthesis) {
    window.speechSynthesis.onvoiceschanged = () =>
      window.speechSynthesis.getVoices();
  }
})();
