#!/usr/bin/env python3
"""
RuhumAI Bootstrap Checker
Runs essential startup validations before launching the server.
"""

import sys
import os
import subprocess
import json
import requests

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import PROJECT_ROOT, OLLAMA_URL, MODEL_NAME

def check_python_version():
    """Check Python version."""
    version = sys.version_info
    if version.major == 3 and version.minor >= 10:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor}.{version.micro} - Need 3.10+")
        return False

def check_directories():
    """Ensure required directories exist."""
    dirs = ["memory", "logs", "config", "automation", "voice", "frontend", "plugins", "tests"]
    missing = []
    for d in dirs:
        path = os.path.join(PROJECT_ROOT, d)
        if not os.path.exists(path):
            try:
                os.makedirs(path, exist_ok=True)
                print(f"✓ Created directory: {d}")
            except Exception as e:
                missing.append(f"{d} (error: {e})")
        else:
            print(f"✓ Directory exists: {d}")

    if missing:
        print(f"✗ Failed to create: {', '.join(missing)}")
        return False
    return True

def check_ollama():
    """Check Ollama installation."""
    try:
        result = subprocess.run(["ollama", "--version"], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print(f"✓ Ollama installed: {result.stdout.strip()}")
            return True
        else:
            print("✗ Ollama command failed")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print("✗ Ollama not found - install from https://ollama.com")
        return False

def check_ollama_service():
    """Check if Ollama service is running."""
    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        if response.status_code == 200:
            print("✓ Ollama service running")
            return True
        else:
            print(f"✗ Ollama service error: {response.status_code}")
            return False
    except requests.RequestException as e:
        print(f"✗ Ollama service not accessible: {e}")
        print("  Start Ollama with: ollama serve")
        return False

def check_model():
    """Check if required model is available."""
    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            model_names = [m["name"] for m in models]
            if MODEL_NAME in model_names:
                print(f"✓ Model '{MODEL_NAME}' available")
                return True
            else:
                print(f"✗ Model '{MODEL_NAME}' not found")
                print(f"  Available: {', '.join(model_names[:3])}")
                print(f"  Pull with: ollama pull {MODEL_NAME}")
                return False
        else:
            print("✗ Could not check models")
            return False
    except requests.RequestException:
        print("✗ Could not check models")
        return False

def check_config():
    """Check configuration validity."""
    try:
        from config.settings import validate_config
        if validate_config():
            print("✓ Configuration valid")
            return True
        else:
            print("✗ Configuration issues found")
            return False
    except Exception as e:
        print(f"✗ Configuration error: {e}")
        return False

def main():
    """Run all bootstrap checks."""
    print("🔧 RuhumAI Bootstrap Check")
    print("=" * 30)

    checks = [
        check_python_version,
        check_directories,
        check_config,
        check_ollama,
        check_ollama_service,
        check_model
    ]

    results = []
    for check in checks:
        try:
            results.append(check())
        except Exception as e:
            print(f"✗ Check failed: {e}")
            results.append(False)

    print("=" * 30)

    if all(results):
        print("🎉 All checks passed! Starting RuhumAI...")
        return 0
    else:
        print("❌ Some checks failed. Please fix issues above.")
        print("   Run 'run_setup_check.bat' for detailed diagnostics.")
        return 1

if __name__ == "__main__":
    sys.exit(main())