/* ── Ruhum AI — Lightweight Assistant Orb
   Subtle emotional state indicator with minimal animations.
   Pure SVG + CSS, ~1KB minified, <5% CPU usage.
   ─────────────────────────────────────────────────────── */

(function () {
  const AssistantOrb = {
    enabled: true,
    state: "idle", // idle, listening, speaking, thinking
    emotional_tone: "neutral", // neutral, happy, focused, calm, curious
    container: null,
    svg: null,

    init() {
      // Create orb container
      const container = document.createElement("div");
      container.id = "assistant-orb-container";
      container.className = "orb-container";
      document.body.appendChild(container);
      this.container = container;

      // Create SVG orb
      this.createOrb();
      this.attachEventListeners();
      this.syncWithVoiceState();
    },

    createOrb() {
      const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
      svg.setAttribute("viewBox", "0 0 100 100");
      svg.setAttribute("class", "orb-svg");
      svg.setAttribute("id", "orb-svg");

      // Background glow (subtle)
      const defs = document.createElementNS("http://www.w3.org/2000/svg", "defs");
      const glow = document.createElementNS("http://www.w3.org/2000/svg", "filter");
      glow.setAttribute("id", "orb-glow");
      glow.innerHTML = `
        <feGaussianBlur stdDeviation="3" result="coloredBlur"/>
        <feMerge>
          <feMergeNode in="coloredBlur"/>
          <feMergeNode in="SourceGraphic"/>
        </feMerge>
      `;
      defs.appendChild(glow);
      svg.appendChild(defs);

      // Main orb circle
      const orb = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      orb.setAttribute("cx", "50");
      orb.setAttribute("cy", "50");
      orb.setAttribute("r", "35");
      orb.setAttribute("class", "orb-core");
      orb.setAttribute("id", "orb-core");
      orb.setAttribute("filter", "url(#orb-glow)");
      svg.appendChild(orb);

      // Animated ring (idle breathing)
      const ring = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      ring.setAttribute("cx", "50");
      ring.setAttribute("cy", "50");
      ring.setAttribute("r", "42");
      ring.setAttribute("class", "orb-ring");
      ring.setAttribute("id", "orb-ring");
      svg.appendChild(ring);

      // Pulses for different states
      const pulseGroup = document.createElementNS("http://www.w3.org/2000/svg", "g");
      pulseGroup.setAttribute("id", "orb-pulse");
      pulseGroup.setAttribute("class", "orb-pulse-group");

      // Pulse circles (for listening/speaking)
      for (let i = 0; i < 3; i++) {
        const pulse = document.createElementNS("http://www.w3.org/2000/svg", "circle");
        pulse.setAttribute("cx", "50");
        pulse.setAttribute("cy", "50");
        pulse.setAttribute("r", "35");
        pulse.setAttribute("class", `orb-pulse-${i}`);
        pulse.setAttribute("fill", "none");
        pulse.setAttribute("stroke", "currentColor");
        pulse.setAttribute("stroke-width", "1.5");
        pulse.setAttribute("opacity", "0.3");
        pulseGroup.appendChild(pulse);
      }
      svg.appendChild(pulseGroup);

      // Optional small emote face (very simple)
      const face = document.createElementNS("http://www.w3.org/2000/svg", "g");
      face.setAttribute("id", "orb-face");
      face.setAttribute("class", "orb-face");

      // Left eye
      const eye1 = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      eye1.setAttribute("cx", "40");
      eye1.setAttribute("cy", "45");
      eye1.setAttribute("r", "3");
      eye1.setAttribute("class", "orb-eye");
      face.appendChild(eye1);

      // Right eye
      const eye2 = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      eye2.setAttribute("cx", "60");
      eye2.setAttribute("cy", "45");
      eye2.setAttribute("r", "3");
      eye2.setAttribute("class", "orb-eye");
      face.appendChild(eye2);

      // Simple mouth (can animate on speaking)
      const mouth = document.createElementNS("http://www.w3.org/2000/svg", "path");
      mouth.setAttribute("d", "M 42 58 Q 50 62 58 58");
      mouth.setAttribute("class", "orb-mouth");
      mouth.setAttribute("fill", "none");
      mouth.setAttribute("stroke", "currentColor");
      mouth.setAttribute("stroke-width", "2");
      mouth.setAttribute("stroke-linecap", "round");
      face.appendChild(mouth);

      svg.appendChild(face);

      this.container.appendChild(svg);
      this.svg = svg;
    },

    setState(newState) {
      if (this.state === newState) return;
      this.state = newState;

      const svg = this.svg;
      if (!svg) return;

      // Remove all state classes
      svg.classList.remove("orb-idle", "orb-listening", "orb-speaking", "orb-thinking");
      svg.classList.add(`orb-${newState}`);

      // Update aria-label for accessibility
      svg.setAttribute("aria-label", `Assistant is ${newState}`);
    },

    setEmotionalTone(tone) {
      if (this.emotional_tone === tone) return;
      this.emotional_tone = tone;

      const svg = this.svg;
      if (!svg) return;

      // Remove old tone classes
      svg.classList.remove(
        "tone-neutral",
        "tone-happy",
        "tone-focused",
        "tone-calm",
        "tone-curious"
      );
      svg.classList.add(`tone-${tone}`);
    },

    attachEventListeners() {
      // Listen for voice events
      window.addEventListener("voice-enabled", () => this.setState("idle"));
      window.addEventListener("voice-disabled", () => this.setState("idle"));
      window.addEventListener("voice-listening", () => this.setState("listening"));
      window.addEventListener("voice-speaking", () => this.setState("speaking"));

      // Listen for chat events
      const originalAppendMsg = window.appendMsg;
      window.appendMsg = (role, text, emotion) => {
        if (role === "ai") {
          this.setState("speaking");
          this.setEmotionalTone(emotion || "neutral");
          setTimeout(() => {
            if (window.voiceEnabled) {
              this.setState("idle");
            }
          }, 2000);
        }
        return originalAppendMsg(role, text, emotion);
      };
    },

    syncWithVoiceState() {
      // Check initial voice state
      if (typeof window.voiceEnabled !== "undefined") {
        this.setState(window.voiceEnabled ? "idle" : "idle");
      }
    },

    toggle(enabled) {
      this.enabled = enabled;
      if (this.container) {
        this.container.style.display = enabled ? "block" : "none";
      }
      localStorage.setItem("orb_enabled", enabled ? "1" : "0");
    },
  };

  // Initialize on DOM ready
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => AssistantOrb.init());
  } else {
    AssistantOrb.init();
  }

  // Export to window
  window.AssistantOrb = AssistantOrb;
})();
