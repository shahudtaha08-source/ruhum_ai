#!/usr/bin/env python3
"""
Ruhum AI Desktop Launcher
Launches Ruhum AI as a native desktop application using pywebview.
"""

import sys
import os
import threading
import time
import webview
from flask import Flask

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def start_flask_app():
    """Start the Flask application in a separate thread."""
    try:
        from server import app
        print("Starting Flask server...")
        app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)
    except Exception as e:
        print(f"Failed to start Flask app: {e}")
        sys.exit(1)

def wait_for_flask(url="http://127.0.0.1:5000/api/system/health", timeout=20):
    deadline = time.time() + timeout
    print(f"Waiting for Flask server at {url}...")
    while time.time() < deadline:
        try:
            import urllib.request
            with urllib.request.urlopen(url, timeout=2) as response:
                if response.status == 200:
                    print("Flask server is ready.")
                    return True
        except Exception:
            print(".", end="", flush=True)
            time.sleep(1)
    print("\nFlask server did not become ready in time.")
    return False


def create_desktop_launcher():
    """Create and configure the desktop window."""
    try:
        # Start Flask in background thread
        flask_thread = threading.Thread(target=start_flask_app, daemon=True)
        flask_thread.start()

        if not wait_for_flask():
            sys.exit(1)

        # Create webview window pointing at the Flask app
        window = webview.create_window(
            'Nashra - Personal Assistant',
            'http://127.0.0.1:5000',
            height=800,
            resizable=True,
            fullscreen=False,
            min_size=(800, 600),
            confirm_close=True,
            text_select=True
        )

        # Start the webview
        webview.start()

    except ImportError:
        print("pywebview not installed. Install with: pip install pywebview")
        sys.exit(1)
    except Exception as e:
        print(f"Failed to create desktop launcher: {e}")
        sys.exit(1)

if __name__ == '__main__':
    create_desktop_launcher()