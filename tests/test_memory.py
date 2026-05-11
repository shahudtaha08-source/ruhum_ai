#!/usr/bin/env python3
"""
Lightweight tests for memory management and classification.
Run with: python tests/test_memory.py
"""

import sys
import os
import json

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from memory import MemoryManager

def test_memory_initialization():
    """Test memory manager initialization."""
    memory = MemoryManager()
    assert memory is not None, "Memory manager should initialize"
    print("✓ Memory initialization test passed")

def test_memory_classification():
    """Test message classification."""
    memory = MemoryManager()
    # Test greeting
    category = memory._classify_message("hello there")
    assert category == "greeting", f"Expected greeting, got {category}"
    # Test task
    category = memory._classify_message("remind me to buy milk")
    assert category == "task", f"Expected task, got {category}"
    # Test knowledge
    category = memory._classify_message("Python is a programming language")
    assert category == "knowledge", f"Expected knowledge, got {category}"
    print("✓ Memory classification test passed")

def test_memory_storage():
    """Test memory storage and retrieval."""
    memory = MemoryManager()
    memory.add_message("user", "test message", "chat")
    messages = memory.get_recent_messages(10)
    assert len(messages) > 0, "Should have stored messages"
    assert messages[-1]["content"] == "test message", "Should retrieve stored message"
    print("✓ Memory storage test passed")

def test_summary_creation():
    """Test summary creation."""
    memory = MemoryManager()
    # Add multiple messages
    for i in range(5):
        memory.add_message("user", f"message {i}", "chat")
    summary = memory.summarize_old_conversations()
    assert summary is not None, "Should create summary"
    print("✓ Summary creation test passed")

def test_json_handling():
    """Test safe JSON handling."""
    memory = MemoryManager()
    # Test with valid JSON
    data = {"test": "data"}
    memory._save_json_safe("test.json", data)
    loaded = memory._load_json_safe("test.json")
    assert loaded == data, "Should save and load JSON correctly"
    # Test with invalid JSON (simulate corruption)
    with open("test.json", "w") as f:
        f.write("invalid json")
    loaded = memory._load_json_safe("test.json")
    assert loaded == {}, "Should handle corrupted JSON safely"
    # Cleanup
    if os.path.exists("test.json"):
        os.remove("test.json")
    print("✓ JSON handling test passed")

def run_all_tests():
    """Run all memory tests."""
    print("Running memory tests...")
    try:
        test_memory_initialization()
        test_memory_classification()
        test_memory_storage()
        test_summary_creation()
        test_json_handling()
        print("\n✅ All memory tests passed!")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False
    return True

if __name__ == "__main__":
    run_all_tests()