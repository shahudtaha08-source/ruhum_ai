#!/usr/bin/env python3
"""
RuhumAI Setup Checker and Startup Validator
Run this script to verify your environment before starting RuhumAI.
"""

import sys
import os
import json
import subprocess
import requests
import importlib

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import PROJECT_ROOT, OLLAMA_URL, MODEL_NAME

class SetupChecker:
    """Comprehensive setup and dependency checker."""

    def __init__(self):
        self.issues = []
        self.warnings = []
        self.passed = []

    def check_python_version(self):
        """Check Python version compatibility."""
        version = sys.version_info
        if version.major == 3 and version.minor >= 10:
            self.passed.append(f"Python {version.major}.{version.minor}.{version.micro} - OK")
        else:
            self.issues.append(f"Python {version.major}.{version.minor}.{version.micro} - RuhumAI requires Python 3.10+")

    def check_dependencies(self):
        """Check required Python packages."""
        required = [
            "flask", "flask_cors", "requests", "speech_recognition", "pyttsx3"
        ]

        for pkg in required:
            try:
                # Handle packages with underscores/dashes
                import_name = pkg.replace("-", "_")
                importlib.import_module(import_name)
                self.passed.append(f"Package '{pkg}' - OK")
            except ImportError:
                self.issues.append(f"Package '{pkg}' - MISSING (run: pip install {pkg})")

    def check_ollama(self):
        """Check Ollama installation and availability."""
        try:
            # Check if ollama command exists
            result = subprocess.run(["ollama", "--version"], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                self.passed.append(f"Ollama installed: {result.stdout.strip()}")
            else:
                self.issues.append("Ollama command failed")
        except (subprocess.TimeoutExpired, FileNotFoundError):
            self.issues.append("Ollama not installed or not in PATH")

    def check_ollama_service(self):
        """Check if Ollama service is running."""
        try:
            response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
            if response.status_code == 200:
                self.passed.append("Ollama service running")
            else:
                self.issues.append(f"Ollama service returned status {response.status_code}")
        except requests.RequestException as e:
            self.issues.append(f"Ollama service not accessible: {e}")

    def check_model(self):
        """Check if required model is available."""
        try:
            response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get("models", [])
                model_names = [m["name"] for m in models]
                if MODEL_NAME in model_names:
                    self.passed.append(f"Model '{MODEL_NAME}' available")
                else:
                    self.warnings.append(f"Model '{MODEL_NAME}' not found. Available: {', '.join(model_names[:3])}")
            else:
                self.issues.append("Could not retrieve model list")
        except requests.RequestException:
            self.issues.append("Could not check models")

    def check_directories(self):
        """Check required directories exist."""
        dirs = [
            "memory",
            "logs",
            "config",
            "automation",
            "voice",
            "frontend",
            "plugins",
            "tests"
        ]

        for d in dirs:
            path = os.path.join(PROJECT_ROOT, d)
            if os.path.exists(path):
                self.passed.append(f"Directory '{d}' exists")
            else:
                self.warnings.append(f"Directory '{d}' missing")

    def check_memory_files(self):
        """Check memory file integrity."""
        memory_files = [
            "memory/chat_memory.json",
            "memory/knowledge_memory.json",
            "memory/assistant_memory.json",
            "memory/tasks.json",
            "memory/summaries.json"
        ]

        for mf in memory_files:
            path = os.path.join(PROJECT_ROOT, mf)
            if os.path.exists(path):
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        json.load(f)
                    self.passed.append(f"Memory file '{mf}' valid")
                except (json.JSONDecodeError, IOError) as e:
                    self.warnings.append(f"Memory file '{mf}' corrupted: {e}")
            else:
                self.warnings.append(f"Memory file '{mf}' missing (will be created)")

    def check_plugins(self):
        """Check plugin files."""
        plugin_dir = os.path.join(PROJECT_ROOT, "plugins")
        if os.path.exists(plugin_dir):
            plugins = [f for f in os.listdir(plugin_dir) if f.endswith('.py')]
            if plugins:
                self.passed.append(f"Found {len(plugins)} plugin(s): {', '.join(plugins)}")
            else:
                self.warnings.append("No plugins found")
        else:
            self.warnings.append("Plugin directory missing")

    def check_voice_deps(self):
        """Check voice dependencies."""
        try:
            import speech_recognition
            self.passed.append("Speech recognition available")
        except ImportError:
            self.warnings.append("Speech recognition not available (voice STT disabled)")

        try:
            import pyttsx3
            self.passed.append("Text-to-speech available")
        except ImportError:
            self.warnings.append("Text-to-speech not available (voice TTS disabled)")

    def check_deployment_readiness(self):
        """Check deployment readiness for portable launch."""
        # Check for required batch files
        batch_files = [
            "start_ruhumai.bat",
            "launch_voice_mode.bat",
            "run_setup_check.bat",
            "install_requirements.bat",
            "repair_environment.bat"
        ]

        missing_batch = []
        for bf in batch_files:
            if not os.path.exists(os.path.join(PROJECT_ROOT, bf)):
                missing_batch.append(bf)

        if missing_batch:
            self.issues.append(f"Missing launcher files: {', '.join(missing_batch)}")
        else:
            self.passed.append("All launcher files present")

        # Check bootstrap.py
        if os.path.exists(os.path.join(PROJECT_ROOT, "bootstrap.py")):
            self.passed.append("Bootstrap validation script present")
        else:
            self.issues.append("Bootstrap script missing")

        # Check .gitignore for temp files
        gitignore_path = os.path.join(PROJECT_ROOT, ".gitignore")
        if os.path.exists(gitignore_path):
            with open(gitignore_path, 'r', encoding='utf-8') as f:
                gitignore_content = f.read()
                temp_patterns = ['logs/', '*.log', '*.tmp', 'temp/', '*.backup']
                missing_patterns = []
                for pattern in temp_patterns:
                    if pattern not in gitignore_content:
                        missing_patterns.append(pattern)
                if missing_patterns:
                    self.warnings.append(f".gitignore missing temp file patterns: {', '.join(missing_patterns)}")
                else:
                    self.passed.append("Temp file patterns in .gitignore")
        else:
            self.warnings.append(".gitignore file missing")

    def check_pyinstaller_compatibility(self):
        """Check PyInstaller compatibility for standalone packaging."""
        try:
            import PyInstaller
            self.passed.append("PyInstaller available for packaging")
        except ImportError:
            self.warnings.append("PyInstaller not installed (standalone packaging disabled)")

        # Check for problematic imports
        problematic_imports = []
        # Note: ollama is not a pip package, it's installed separately

        if problematic_imports:
            self.warnings.append(f"Missing core dependencies for packaging: {', '.join(problematic_imports)}")

        # Check for hidden imports that might be needed
        hidden_imports = [
            'speech_recognition',
            'pyttsx3',
            'pyautogui',
            'keyboard',
            'psutil'
        ]

        missing_hidden = []
        for imp in hidden_imports:
            try:
                importlib.import_module(imp)
            except ImportError:
                missing_hidden.append(imp)

        if missing_hidden:
            self.warnings.append(f"Optional imports for packaging: {', '.join(missing_hidden)} (may need --hidden-import)")

    def check_folder_integrity(self):
        """Check folder structure integrity."""
        required_dirs = [
            "core",
            "documents",
            "frontend",
            "memory",
            "plugins",
            "tests"
        ]

        missing_dirs = []
        for rd in required_dirs:
            if not os.path.exists(os.path.join(PROJECT_ROOT, rd)):
                missing_dirs.append(rd)

        if missing_dirs:
            self.issues.append(f"Missing directories: {', '.join(missing_dirs)}")
        else:
            self.passed.append("All required directories present")

        # Check for temp/log directories that should be clean
        temp_dirs = ["logs", "temp"]
        for td in temp_dirs:
            temp_path = os.path.join(PROJECT_ROOT, td)
            if os.path.exists(temp_path):
                try:
                    files = os.listdir(temp_path)
                    if files:
                        self.warnings.append(f"Temp directory '{td}' contains {len(files)} file(s) - consider cleanup")
                    else:
                        self.passed.append(f"Temp directory '{td}' is clean")
                except PermissionError:
                    self.warnings.append(f"Cannot access temp directory '{td}'")
            else:
                self.passed.append(f"Temp directory '{td}' not present (will be created as needed)")

    def run_checks(self):
        """Run all setup checks."""
        print("🔍 Checking RuhumAI Setup...\n")

        checks = [
            self.check_python_version,
            self.check_dependencies,
            self.check_ollama,
            self.check_ollama_service,
            self.check_model,
            self.check_directories,
            self.check_memory_files,
            self.check_plugins,
            self.check_voice_deps,
            self.check_deployment_readiness,
            self.check_pyinstaller_compatibility,
            self.check_folder_integrity
        ]

        for check in checks:
            try:
                check()
            except Exception as e:
                self.issues.append(f"Check failed: {e}")

        # Report results
        if self.passed:
            print("✅ PASSED:")
            for item in self.passed:
                print(f"  ✓ {item}")

        if self.warnings:
            print("\n⚠️  WARNINGS:")
            for item in self.warnings:
                print(f"  ! {item}")

        if self.issues:
            print("\n❌ ISSUES:")
            for item in self.issues:
                print(f"  ✗ {item}")

        print(f"\n📊 Summary: {len(self.passed)} passed, {len(self.warnings)} warnings, {len(self.issues)} issues")

        if self.issues:
            print("\n🚨 RuhumAI may not start properly. Please fix the issues above.")
            return False
        else:
            print("\n🎉 Setup looks good! Run 'python server.py' to start RuhumAI.")
            return True

def main():
    checker = SetupChecker()
    success = checker.run_checks()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()