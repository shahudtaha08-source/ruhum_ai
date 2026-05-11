#!/usr/bin/env python3
"""
Lightweight tests for intent routing and confidence scoring.
Run with: python tests/test_intent_routing.py
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.intent_router import IntentRouter

class MockAssistant:
    def respond(self, message, context):
        return f"Mock response to: {message}"

class MockPluginManager:
    def list_plugins(self):
        return ["test_plugin"]
    def run(self, name, query):
        return f"Plugin {name} executed: {query}"

def test_greeting_detection():
    """Test greeting intent detection."""
    router = IntentRouter(MockAssistant(), MockPluginManager())
    intent, details = router._detect_intent("hello")
    assert intent == "greeting", f"Expected greeting, got {intent}"
    assert details["confidence"] == 0.95, f"Expected 0.95 confidence, got {details['confidence']}"
    print("✓ Greeting detection test passed")

def test_thanks_detection():
    """Test thanks intent detection."""
    router = IntentRouter(MockAssistant(), MockPluginManager())
    intent, details = router._detect_intent("thank you")
    assert intent == "thanks", f"Expected thanks, got {intent}"
    assert details["confidence"] == 0.95, f"Expected 0.95 confidence, got {details['confidence']}"
    print("✓ Thanks detection test passed")

def test_ack_detection():
    """Test acknowledgement intent detection."""
    router = IntentRouter(MockAssistant(), MockPluginManager())
    intent, details = router._detect_intent("okay")
    assert intent == "ack", f"Expected ack, got {intent}"
    assert details["confidence"] == 0.90, f"Expected 0.90 confidence, got {details['confidence']}"
    print("✓ Ack detection test passed")

def test_bye_detection():
    """Test goodbye intent detection."""
    router = IntentRouter(MockAssistant(), MockPluginManager())
    intent, details = router._detect_intent("bye")
    assert intent == "bye", f"Expected bye, got {intent}"
    assert details["confidence"] == 0.95, f"Expected 0.95 confidence, got {details['confidence']}"
    print("✓ Bye detection test passed")

def test_plugin_detection():
    """Test plugin intent detection."""
    router = IntentRouter(MockAssistant(), MockPluginManager())
    intent, details = router._detect_intent("test_plugin do something")
    assert intent == "plugin", f"Expected plugin, got {intent}"
    assert details["name"] == "test_plugin", f"Expected test_plugin, got {details['name']}"
    assert details["query"] == "do something", f"Expected 'do something', got {details['query']}"
    print("✓ Plugin detection test passed")

def test_automation_detection():
    """Test automation intent detection."""
    router = IntentRouter(MockAssistant(), MockPluginManager())
    intent, details = router._detect_intent("open notepad")
    assert intent == "automation", f"Expected automation, got {intent}"
    assert details["action"] == "open_notepad", f"Expected open_notepad, got {details['action']}"
    assert details["confidence"] == 0.9, f"Expected 0.9 confidence, got {details['confidence']}"
    print("✓ Automation detection test passed")

def test_chat_fallback():
    """Test chat fallback for unknown intents."""
    router = IntentRouter(MockAssistant(), MockPluginManager())
    intent, details = router._detect_intent("random message")
    assert intent == "chat", f"Expected chat, got {intent}"
    assert details["confidence"] == 0.30, f"Expected 0.30 confidence, got {details['confidence']}"
    print("✓ Chat fallback test passed")

def test_blocked_automation():
    """Test that dangerous requests fall back to chat."""
    router = IntentRouter(MockAssistant(), MockPluginManager())
    intent, details = router._detect_intent("delete files")
    assert intent == "chat", f"Expected chat for blocked request, got {intent}"
    print("✓ Blocked automation test passed")

def run_all_tests():
    """Run all intent routing tests."""
    print("Running intent routing tests...")
    try:
        test_greeting_detection()
        test_thanks_detection()
        test_ack_detection()
        test_bye_detection()
        test_plugin_detection()
        test_automation_detection()
        test_chat_fallback()
        test_blocked_automation()
        print("\n✅ All intent routing tests passed!")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False
    return True

if __name__ == "__main__":
    run_all_tests()