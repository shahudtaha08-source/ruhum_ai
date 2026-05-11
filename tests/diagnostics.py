#!/usr/bin/env python3
"""
Lightweight diagnostic utilities for RuhumAI.
Run with: python tests/diagnostics.py
"""

import sys
import os
import json

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.intent_router import IntentRouter
from memory import MemoryManager
from plugin_manager import PluginManager
from automation.safety import validate_request
from automation.action_registry import list_actions
from voice.voice_manager import VoiceManager

class MockAssistant:
    def respond(self, message, context):
        return f"Mock response to: {message}"

class MockPluginManager:
    def list_plugins(self):
        return ["test_plugin"]
    def run(self, name, query):
        return f"Plugin {name} executed: {query}"

def diagnose_routing():
    """Diagnose intent routing functionality."""
    print("=== Routing Diagnostics ===")
    router = IntentRouter(MockAssistant(), MockPluginManager())

    test_messages = [
        "hello",
        "thank you",
        "okay",
        "bye",
        "test_plugin do something",
        "open notepad",
        "delete files",
        "random message"
    ]

    for msg in test_messages:
        intent, details = router._detect_intent(msg)
        confidence = details.get("confidence", 0.0)
        print(f"  '{msg}' -> {intent} (confidence: {confidence:.2f})")

    print("✓ Routing diagnostics completed\n")

def diagnose_memory():
    """Diagnose memory management."""
    print("=== Memory Diagnostics ===")
    memory = MemoryManager()

    # Basic stats
    recent = memory.get_recent_messages(100)
    print(f"  Recent messages: {len(recent)}")

    # Classification test
    test_msgs = ["hello", "buy milk", "Python is great"]
    for msg in test_msgs:
        category = memory._classify_message(msg)
        print(f"  '{msg}' -> {category}")

    # Summary status
    summaries = memory._load_json_safe("memory/summaries.json")
    print(f"  Stored summaries: {len(summaries) if summaries else 0}")

    print("✓ Memory diagnostics completed\n")

def diagnose_plugins():
    """Diagnose plugin system."""
    print("=== Plugin Diagnostics ===")
    manager = PluginManager()

    plugins = manager.list_plugins()
    print(f"  Loaded plugins: {len(plugins)}")
    for plugin in plugins:
        print(f"    - {plugin}")

    print("✓ Plugin diagnostics completed\n")

def diagnose_automation():
    """Diagnose automation safety."""
    print("=== Automation Diagnostics ===")
    actions = list_actions()
    print(f"  Approved actions: {len(actions)}")
    for action in actions:
        print(f"    - {action}")

    # Safety tests
    safe_requests = ["open notepad", "launch calculator"]
    unsafe_requests = ["delete files", "shutdown pc", "run powershell"]

    print("  Safety validation:")
    for req in safe_requests + unsafe_requests:
        valid, reason = validate_request(req, 0.9)
        status = "✓" if (req in safe_requests and valid) or (req in unsafe_requests and not valid) else "✗"
        print(f"    {status} '{req}' -> {'valid' if valid else 'blocked'}: {reason}")

    print("✓ Automation diagnostics completed\n")

def diagnose_voice():
    """Diagnose voice system."""
    print("=== Voice Diagnostics ===")
    voice_mgr = VoiceManager()

    status = voice_mgr.get_voice_status()
    print(f"  Voice mode enabled: {status['voice_mode']}")
    print(f"  STT available: {status['stt_available']}")
    print(f"  TTS available: {status['tts_available']}")
    print(f"  TTS currently speaking: {status['tts_speaking']}")

    if status['stt_available'] and status['tts_available']:
        print("  ✓ Voice system ready")
    else:
        print("  ⚠ Voice system has limitations")

    print("✓ Voice diagnostics completed\n")

def diagnose_memory_health():
    """Diagnose memory subsystem health."""
    print("=== Memory Subsystem Health ===")
    memory = MemoryManager()

    # Check file integrity
    memory_files = [
        "memory/chat_memory.json",
        "memory/assistant_memory.json",
        "memory/knowledge_memory.json",
        "memory/tasks.json",
        "memory/summaries.json"
    ]

    for mf in memory_files:
        path = os.path.join(PROJECT_ROOT, mf)
        if os.path.exists(path):
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    json.load(f)
                print(f"  ✓ {mf} - valid")
            except json.JSONDecodeError:
                print(f"  ✗ {mf} - corrupted")
        else:
            print(f"  ! {mf} - missing")

    # Check memory operations
    try:
        memory.add_message("test", "test", "test")
        messages = memory.get_recent_messages(1)
        if messages:
            print("  ✓ Memory read/write operations working")
        else:
            print("  ✗ Memory operations failed")
    except Exception as e:
        print(f"  ✗ Memory operations error: {e}")

    print("✓ Memory health diagnostics completed\n")

def diagnose_plugin_health():
    """Diagnose plugin subsystem health."""
    print("=== Plugin Subsystem Health ===")
    manager = PluginManager()

    try:
        plugins = manager.list_plugins()
        print(f"  Loaded plugins: {len(plugins)}")
        for plugin in plugins:
            print(f"    - {plugin}")
        print("  ✓ Plugin loading successful")
    except Exception as e:
        print(f"  ✗ Plugin loading failed: {e}")

    print("✓ Plugin health diagnostics completed\n")

def diagnose_automation_health():
    """Diagnose automation subsystem health."""
    print("=== Automation Subsystem Health ===")
    from automation.safety import validate_request, is_action_approved
    from automation.action_registry import list_actions

    actions = list_actions()
    print(f"  Registered actions: {len(actions)}")

    # Test safety validation
    test_cases = [
        ("open notepad", True),
        ("delete files", False),
        ("random safe text", True)
    ]

    for text, should_pass in test_cases:
        valid, reason = validate_request(text, 0.9)
        status = "✓" if valid == should_pass else "✗"
        print(f"  {status} '{text}' validation: {valid} ({reason})")

    print("✓ Automation health diagnostics completed\n")

def diagnose_model_connectivity():
    """Diagnose model connectivity."""
    print("=== Model Connectivity ===")
    from config.settings import OLLAMA_URL, MODEL_NAME
    import requests

    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            if any(m["name"] == MODEL_NAME for m in models):
                print(f"  ✓ Model '{MODEL_NAME}' available and connected")
            else:
                print(f"  ✗ Model '{MODEL_NAME}' not found in available models")
        else:
            print(f"  ✗ Ollama API error: {response.status_code}")
    except requests.RequestException as e:
        print(f"  ✗ Connection failed: {e}")

    print("✓ Model connectivity diagnostics completed\n")

def run_full_diagnostics():
    """Run all diagnostic checks."""
    print("Running RuhumAI diagnostics...\n")
    try:
        diagnose_routing()
        diagnose_memory()
        diagnose_plugins()
        diagnose_automation()
        diagnose_voice()
        diagnose_memory_health()
        diagnose_plugin_health()
        diagnose_automation_health()
        diagnose_model_connectivity()
        print("🎉 All diagnostics completed successfully!")
    except Exception as e:
        print(f"❌ Diagnostics failed: {e}")
        return False
    return True

if __name__ == "__main__":
    run_full_diagnostics()