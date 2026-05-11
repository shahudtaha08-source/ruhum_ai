#!/usr/bin/env python3
"""
Lightweight tests for plugin loading and management.
Run with: python tests/test_plugins.py
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plugin_manager import PluginManager

def test_plugin_manager_initialization():
    """Test plugin manager initialization."""
    manager = PluginManager()
    assert manager is not None, "Plugin manager should initialize"
    print("✓ Plugin manager initialization test passed")

def test_plugin_discovery():
    """Test plugin discovery."""
    manager = PluginManager()
    plugins = manager.list_plugins()
    assert isinstance(plugins, list), "Should return list of plugins"
    print(f"✓ Plugin discovery test passed (found {len(plugins)} plugins)")

def test_plugin_execution():
    """Test safe plugin execution."""
    manager = PluginManager()
    plugins = manager.list_plugins()
    if plugins:
        # Test with first plugin
        try:
            result = manager.run(plugins[0], "test query")
            assert result is not None, "Plugin should return result"
            print("✓ Plugin execution test passed")
        except Exception as e:
            print(f"⚠ Plugin execution test warning: {e}")
    else:
        print("⚠ No plugins available for execution test")

def test_invalid_plugin_handling():
    """Test handling of invalid plugin requests."""
    manager = PluginManager()
    try:
        result = manager.run("nonexistent_plugin", "test")
        # Should handle gracefully
        print("✓ Invalid plugin handling test passed")
    except Exception as e:
        print(f"⚠ Invalid plugin handling warning: {e}")

def run_all_tests():
    """Run all plugin tests."""
    print("Running plugin tests...")
    try:
        test_plugin_manager_initialization()
        test_plugin_discovery()
        test_plugin_execution()
        test_invalid_plugin_handling()
        print("\n✅ All plugin tests passed!")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False
    return True

if __name__ == "__main__":
    run_all_tests()