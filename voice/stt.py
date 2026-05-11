#!/usr/bin/env python3
"""
Offline speech-to-text module for RuhumAI.
Uses press-to-talk workflow only - no continuous listening.
"""

import logging
import speech_recognition as sr

logger = logging.getLogger('RuhumAI')

class SpeechToText:
    """Offline speech-to-text handler."""

    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self.available = False

        try:
            self.microphone = sr.Microphone()
            # Test microphone availability
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            self.available = True
            logger.info("STT initialized successfully")
        except Exception as e:
            logger.warning(f"STT initialization failed: {e}")
            self.available = False

    def listen_once(self, timeout=5):
        """
        Listen for speech once and convert to text.
        Returns transcribed text or None if failed.
        """
        if not self.available:
            logger.warning("STT not available")
            return None

        try:
            with self.microphone as source:
                logger.info("Listening... (press-to-talk)")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)

            # Use offline recognition (CMU Sphinx)
            text = self.recognizer.recognize_sphinx(audio)
            logger.info(f"STT result: '{text}'")
            return text

        except sr.WaitTimeoutError:
            logger.info("STT timeout - no speech detected")
            return None
        except sr.UnknownValueError:
            logger.warning("STT could not understand audio")
            return None
        except sr.RequestError as e:
            logger.error(f"STT request error: {e}")
            return None
        except Exception as e:
            logger.error(f"STT unexpected error: {e}")
            return None

    def is_available(self):
        """Check if STT is available."""
        return self.available