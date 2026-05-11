#!/usr/bin/env python3
"""
Voice manager for coordinating speech input/output in RuhumAI.
Provides optional voice interface layer without affecting core functionality.
"""

import logging
import time
from voice.stt import SpeechToText
from voice.tts import TextToSpeech

logger = logging.getLogger('RuhumAI')

class VoiceManager:
    """Manages voice input/output coordination."""

    def __init__(self):
        self.stt = SpeechToText()
        self.tts = TextToSpeech()
        self.voice_mode = False  # Disabled by default
        logger.info("Voice manager initialized")

    def enable_voice_mode(self):
        """Enable voice interaction mode."""
        if self.stt.is_available() and self.tts.is_available():
            self.voice_mode = True
            logger.info("Voice mode enabled")
            return True
        else:
            logger.warning("Voice mode cannot be enabled - missing capabilities")
            return False

    def disable_voice_mode(self):
        """Disable voice interaction mode."""
        self.voice_mode = False
        self.tts.stop()  # Stop any ongoing speech
        logger.info("Voice mode disabled")

    def is_voice_enabled(self):
        """Check if voice mode is enabled."""
        return self.voice_mode

    def listen_and_get_text(self):
        """
        Listen for speech and return transcribed text.
        Returns text string or None if failed/unavailable.
        """
        if not self.voice_mode:
            logger.debug("Voice mode not enabled")
            return None

        return self.stt.listen_once()

    def speak_response(self, text, interrupt=False):
        """
        Speak response text.
        Returns True if successful.
        """
        if not self.voice_mode:
            logger.debug("Voice mode not enabled")
            return False

        return self.tts.speak(text, interrupt)

    def get_voice_status(self):
        """Get voice system status."""
        return {
            "voice_mode": self.voice_mode,
            "stt_available": self.stt.is_available(),
            "tts_available": self.tts.is_available(),
            "tts_speaking": self.tts.is_speaking()
        }

    def voice_interaction_cycle(self, assistant):
        """
        Complete voice interaction cycle: listen -> process -> speak.
        Returns (success, response_text, user_text)
        """
        if not self.voice_mode:
            logger.warning("Voice interaction attempted but voice mode disabled")
            return False, None, None

        # Step 1: Listen
        user_text = self.listen_and_get_text()
        if not user_text:
            # Failed to get input, speak error
            self.speak_response("Sorry, I didn't hear anything. Please try again.")
            return False, "Sorry, I didn't hear anything. Please try again.", None

        # Step 2: Process through assistant
        try:
            logger.info(f"Voice input: {user_text}")
            response = assistant.respond(user_text, {})
            logger.info(f"Assistant response: {response}")

            # Step 3: Speak response
            success = self.speak_response(response)
            return success, response, user_text

        except Exception as e:
            logger.error(f"Voice interaction error: {e}")
            error_msg = "Sorry, there was an error processing your request."
            self.speak_response(error_msg)
            return False, error_msg, user_text