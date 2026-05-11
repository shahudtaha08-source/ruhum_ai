#!/usr/bin/env python3
"""
Offline text-to-speech module for RuhumAI.
Uses system TTS engines for lightweight voice playback.
"""

import logging
import pyttsx3
import threading

logger = logging.getLogger('RuhumAI')

class TextToSpeech:
    """Offline text-to-speech handler."""

    def __init__(self):
        self.engine = None
        self.available = False
        self.speaking = False

        try:
            self.engine = pyttsx3.init()
            # Configure for lightweight usage
            self.engine.setProperty('rate', 180)  # Speed
            self.engine.setProperty('volume', 0.8)  # Volume
            self.available = True
            logger.info("TTS initialized successfully")
        except Exception as e:
            logger.warning(f"TTS initialization failed: {e}")
            self.available = False

    def speak(self, text, interrupt_current=False):
        """
        Speak text using offline TTS.
        Returns True if successful, False otherwise.
        """
        if not self.available:
            logger.warning("TTS not available")
            return False

        if self.speaking and not interrupt_current:
            logger.info("TTS busy, skipping")
            return False

        try:
            if self.speaking and interrupt_current:
                self.engine.stop()

            self.speaking = True
            logger.info(f"TTS speaking: '{text[:50]}...'")

            def speak_thread():
                try:
                    self.engine.say(text)
                    self.engine.runAndWait()
                finally:
                    self.speaking = False

            # Run in thread to avoid blocking
            thread = threading.Thread(target=speak_thread, daemon=True)
            thread.start()

            return True

        except Exception as e:
            logger.error(f"TTS speak error: {e}")
            self.speaking = False
            return False

    def stop(self):
        """Stop current speech."""
        if self.available and self.speaking:
            try:
                self.engine.stop()
                self.speaking = False
                logger.info("TTS stopped")
            except Exception as e:
                logger.error(f"TTS stop error: {e}")

    def is_available(self):
        """Check if TTS is available."""
        return self.available

    def is_speaking(self):
        """Check if currently speaking."""
        return self.speaking