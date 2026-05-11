#!/usr/bin/env python3
"""
Lightweight tests for automation safety and action registry.
Run with: python tests/test_automation.py
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from automation.safety import validate_request, is_action_approved
from automation.action_registry import get_action, list_actions

def test_action_registry():
    """Test action registry functionality."""
    actions = list_actions()
    assert len(actions) > 0, "Should have approved actions"
    assert "open_notepad" in actions, "Should include notepad action"
    print("✓ Action registry test passed")

def test_action_metadata():
    """Test action metadata retrieval."""
    action = get_action("open_notepad")
    assert action is not None, "Should retrieve action metadata"
    assert "description" in action, "Should have description"
    assert "callable" in action, "Should have callable"
    print("✓ Action metadata test passed")

def test_valid_request_validation():
    """Test validation of valid requests."""
    valid, reason = validate_request("open notepad", 0.9)
    assert valid == True, f"Valid request should pass, got {valid}: {reason}"
    print("✓ Valid request validation test passed")

def test_low_confidence_rejection():
    """Test rejection of low confidence requests."""
    valid, reason = validate_request("open notepad", 0.5)
    assert valid == False, f"Low confidence should be rejected, got {valid}: {reason}"
    assert "confidence" in reason.lower(), "Should mention confidence"
    print("✓ Low confidence rejection test passed")

def test_blocked_keyword_rejection():
    """Test rejection of blocked keywords."""
    blocked_requests = [
        "delete files",
        "shutdown pc",
        "run powershell script",
        "format drive",
        "execute command"
    ]
    for request in blocked_requests:
        valid, reason = validate_request(request, 0.9)
        assert valid == False, f"Blocked request '{request}' should be rejected, got {valid}: {reason}"
        assert any(keyword in reason.lower() for keyword in ["blocked", "delete", "shutdown", "powershell", "format", "execute"]), f"Should mention blocking reason for '{request}'"
    print("✓ Blocked keyword rejection test passed")

def test_action_approval():
    """Test action approval checking."""
    assert is_action_approved("open_notepad") == True, "Approved action should pass"
    assert is_action_approved("nonexistent_action") == False, "Unapproved action should fail"
    print("✓ Action approval test passed")

def run_all_tests():
    """Run all automation tests."""
    print("Running automation tests...")
    try:
        test_action_registry()
        test_action_metadata()
        test_valid_request_validation()
        test_low_confidence_rejection()
        test_blocked_keyword_rejection()
        test_action_approval()
        print("\n✅ All automation tests passed!")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False
    return True

if __name__ == "__main__":
    run_all_tests()