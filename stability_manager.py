"""
stability_manager.py — RuhumAI Stability Module
Lightweight runtime stability and resource management for long sessions.
Handles memory growth, log rotation, cleanup, and diagnostics.
"""

import os
import json
import time
import psutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any

# Configuration
MEMORY_DIR = Path("memory")
LOG_DIR = Path("logs")
MAX_CHAT_HISTORY = 50  # Keep last 50 conversations
MAX_REMINDER_HISTORY = 100  # Keep last 100 reminders
MAX_SCHEDULE_HISTORY = 50  # Keep last 50 schedules
MAX_LOG_SIZE_MB = 10  # Rotate when log exceeds 10 MB
MAX_LOG_FILES = 3  # Keep only 3 rotated logs
CLEANUP_INTERVAL_HOURS = 4  # Run cleanup every 4 hours
MEMORY_CHECK_INTERVAL = 300  # Check memory every 5 minutes


class StabilityManager:
    """Lightweight stability and resource management."""

    def __init__(self):
        self.last_cleanup = time.time()
        self.last_memory_check = time.time()
        self.uptime_start = time.time()
        self.cleanup_count = 0
        self.memory_warnings = 0
        
        # Statistics counters
        self.total_conversations = 0
        self.reminders_triggered = 0
        self.memory_cleanups = 0
        self.maintenance_runs = 0

        # Ensure directories exist
        MEMORY_DIR.mkdir(exist_ok=True)
        LOG_DIR.mkdir(exist_ok=True)

    def increment_conversation_count(self):
        """Increment total conversation count."""
        self.total_conversations += 1

    def increment_reminder_triggered(self):
        """Increment reminders triggered count."""
        self.reminders_triggered += 1

    def increment_memory_cleanup(self):
        """Increment memory cleanup count."""
        self.memory_cleanups += 1

    def increment_maintenance_run(self):
        """Increment maintenance run count."""
        self.maintenance_runs += 1

    def get_memory_usage(self) -> Dict[str, Any]:
        """Get current memory usage statistics."""
        try:
            process = psutil.Process()
            memory_info = process.memory_info()
            memory_percent = process.memory_percent()

            return {
                "rss_mb": memory_info.rss / (1024 * 1024),  # Resident Set Size
                "vms_mb": memory_info.vms / (1024 * 1024),  # Virtual Memory Size
                "percent": memory_percent,
                "warnings": self.memory_warnings
            }
        except Exception as e:
            return {"error": str(e)}

    def get_file_sizes(self) -> Dict[str, float]:
        """Get sizes of key data files in MB."""
        files_to_check = {
            "chat_memory": MEMORY_DIR / "chat_memory.json",
            "assistant_memory": MEMORY_DIR / "assistant_memory.json",
            "reminders": MEMORY_DIR / "reminders.json",
            "schedules": MEMORY_DIR / "schedules.json",
            "tasks": MEMORY_DIR / "tasks.json",
            "app_log": LOG_DIR / "assistant.log"
        }

        sizes = {}
        for name, path in files_to_check.items():
            try:
                if path.exists():
                    size_mb = path.stat().st_size / (1024 * 1024)
                    sizes[name] = round(size_mb, 2)
                else:
                    sizes[name] = 0.0
            except Exception:
                sizes[name] = -1.0  # Error indicator

        return sizes

    def get_uptime(self) -> float:
        """Return the current uptime in hours."""
        return (time.time() - self.uptime_start) / 3600.0

    def should_cleanup(self) -> bool:
        """Check if cleanup should run based on interval."""
        elapsed_hours = (time.time() - self.last_cleanup) / 3600
        return elapsed_hours >= CLEANUP_INTERVAL_HOURS

    def trim_chat_history(self) -> bool:
        """Keep only recent chat history to prevent memory bloat."""
        chat_file = MEMORY_DIR / "chat_memory.json"
        if not chat_file.exists():
            return False

        try:
            with open(chat_file, "r", encoding="utf-8") as f:
                history = json.load(f)

            if len(history) > MAX_CHAT_HISTORY:
                # Keep most recent conversations
                history = history[-MAX_CHAT_HISTORY:]

                # Write back atomically
                temp_file = chat_file.with_suffix(".tmp")
                with open(temp_file, "w", encoding="utf-8") as f:
                    json.dump(history, f, indent=2, ensure_ascii=False)
                temp_file.replace(chat_file)

                self.increment_memory_cleanup()
                return True
            return False

        except Exception as e:
            print(f"Warning: Failed to trim chat history: {e}")
            return False

    def cleanup_old_reminders(self) -> int:
        """Remove completed reminders older than 30 days."""
        reminders_file = MEMORY_DIR / "reminders.json"
        if not reminders_file.exists():
            return 0

        try:
            with open(reminders_file, "r", encoding="utf-8") as f:
                reminders = json.load(f)

            if not isinstance(reminders, list):
                return 0

            now = datetime.now()
            threshold = now - timedelta(days=30)
            original_count = len(reminders)

            # Keep recent reminders and incomplete ones
            filtered = []
            for reminder in reminders:
                try:
                    # Keep if not completed or completed recently
                    if not reminder.get("completed", False):
                        filtered.append(reminder)
                    else:
                        completed_at = datetime.fromisoformat(reminder.get("completed_at", reminder.get("created_at", "")))
                        if completed_at > threshold:
                            filtered.append(reminder)
                except (ValueError, KeyError):
                    # Keep if we can't parse dates
                    filtered.append(reminder)

            if len(filtered) < original_count:
                # Write back atomically
                temp_file = reminders_file.with_suffix(".tmp")
                with open(temp_file, "w", encoding="utf-8") as f:
                    json.dump(filtered, f, indent=2, ensure_ascii=False)
                temp_file.replace(reminders_file)

                return original_count - len(filtered)

            return 0

        except Exception as e:
            print(f"Warning: Failed to cleanup reminders: {e}")
            return 0

    def cleanup_old_schedules(self) -> int:
        """Remove old completed schedule executions."""
        schedules_file = MEMORY_DIR / "schedules.json"
        if not schedules_file.exists():
            return 0

        try:
            with open(schedules_file, "r", encoding="utf-8") as f:
                schedules = json.load(f)

            if not isinstance(schedules, list):
                return 0

            now = datetime.now()
            threshold = now - timedelta(days=7)  # Keep last 7 days of execution history
            cleaned_count = 0

            for schedule in schedules:
                if "execution_history" in schedule and isinstance(schedule["execution_history"], list):
                    original_len = len(schedule["execution_history"])
                    # Filter recent executions
                    recent_executions = [
                        exec for exec in schedule["execution_history"]
                        if datetime.fromisoformat(exec.get("timestamp", "")) > threshold
                    ]
                    schedule["execution_history"] = recent_executions
                    cleaned_count += original_len - len(recent_executions)

            if cleaned_count > 0:
                # Write back atomically
                temp_file = schedules_file.with_suffix(".tmp")
                with open(temp_file, "w", encoding="utf-8") as f:
                    json.dump(schedules, f, indent=2, ensure_ascii=False)
                temp_file.replace(schedules_file)

            return cleaned_count

        except Exception as e:
            print(f"Warning: Failed to cleanup schedules: {e}")
            return 0

    def rotate_logs(self) -> bool:
        """Rotate log file if it exceeds size limit."""
        log_file = LOG_DIR / "assistant.log"
        if not log_file.exists():
            return False

        try:
            file_size_mb = log_file.stat().st_size / (1024 * 1024)

            if file_size_mb > MAX_LOG_SIZE_MB:
                # Create backup with timestamp
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_file = LOG_DIR / f"assistant_{timestamp}.log"
                log_file.rename(backup_file)

                # Create fresh log file
                log_file.touch()

                # Keep only recent rotated logs
                log_files = sorted(
                    LOG_DIR.glob("assistant_*.log"),
                    key=lambda x: x.stat().st_mtime,
                    reverse=True
                )
                for old_log in log_files[MAX_LOG_FILES:]:
                    try:
                        old_log.unlink()
                    except Exception:
                        pass

                return True

            return False

        except Exception as e:
            print(f"Warning: Failed to rotate logs: {e}")
            return False

    def cleanup_temp_files(self) -> int:
        """Remove temporary files older than 1 day."""
        count = 0
        now = time.time()
        threshold = now - (24 * 3600)  # 1 day

        try:
            # Clean memory directory temp files
            for pattern in ["*.tmp", "*.backup"]:
                for file_path in MEMORY_DIR.glob(pattern):
                    try:
                        if file_path.stat().st_mtime < threshold:
                            file_path.unlink()
                            count += 1
                    except Exception:
                        pass

            # Clean log directory old logs beyond our limit
            log_files = sorted(
                LOG_DIR.glob("assistant_*.log"),
                key=lambda x: x.stat().st_mtime
            )
            # Keep only the most recent MAX_LOG_FILES backups
            for old_log in log_files[:-MAX_LOG_FILES]:
                try:
                    old_log.unlink()
                    count += 1
                except Exception:
                    pass

        except Exception as e:
            print(f"Warning: Failed to cleanup temp files: {e}")

        return count

    def check_memory_pressure(self) -> bool:
        """Check for memory pressure and log warnings."""
        elapsed_minutes = (time.time() - self.last_memory_check) / 60

        if elapsed_minutes >= (MEMORY_CHECK_INTERVAL / 60):
            memory_info = self.get_memory_usage()

            if isinstance(memory_info, dict) and "percent" in memory_info:
                if memory_info["percent"] > 80:  # High memory usage
                    self.memory_warnings += 1
                    print(f"Warning: High memory usage detected: {memory_info['percent']:.1f}%")
                    return True

            self.last_memory_check = time.time()

        return False

    def run_maintenance(self) -> Dict[str, Any]:
        """Execute all maintenance tasks."""
        self.increment_maintenance_run()
        
        results = {
            "timestamp": datetime.now().isoformat(),
            "uptime_hours": round(self.get_uptime(), 1),
            "cleanup_count": self.cleanup_count,
            "memory_warnings": self.memory_warnings,
            "chat_trimmed": False,
            "reminders_cleaned": 0,
            "schedules_cleaned": 0,
            "logs_rotated": False,
            "temp_files_removed": 0,
            "memory_pressure": False
        }

        if self.should_cleanup():
            results["chat_trimmed"] = self.trim_chat_history()
            
            # Use manager cleanup methods for better integration
            try:
                from productivity.reminders import get_reminder_manager
                reminder_manager = get_reminder_manager()
                results["reminders_cleaned"] = reminder_manager.cleanup_old_reminders()
            except Exception as e:
                print(f"Warning: Failed to cleanup reminders via manager: {e}")
                results["reminders_cleaned"] = self.cleanup_old_reminders()
            
            try:
                from productivity.scheduler import get_scheduler
                scheduler = get_scheduler()
                results["schedules_cleaned"] = scheduler.cleanup_old_executions()
            except Exception as e:
                print(f"Warning: Failed to cleanup schedules via manager: {e}")
                results["schedules_cleaned"] = self.cleanup_old_schedules()
            
            results["logs_rotated"] = self.rotate_logs()
            results["temp_files_removed"] = self.cleanup_temp_files()
            self.last_cleanup = time.time()
            self.cleanup_count += 1

        results["memory_pressure"] = self.check_memory_pressure()
        results["file_sizes"] = self.get_file_sizes()
        results["memory_usage"] = self.get_memory_usage()

        return results

    def get_diagnostics(self) -> Dict[str, Any]:
        """Get comprehensive system diagnostics."""
        return {
            "uptime_hours": round(self.get_uptime(), 1),
            "memory_usage": self.get_memory_usage(),
            "file_sizes_mb": self.get_file_sizes(),
            "cleanup_stats": {
                "last_cleanup": datetime.fromtimestamp(self.last_cleanup).isoformat(),
                "total_cleanups": self.cleanup_count,
                "memory_warnings": self.memory_warnings
            },
            "statistics": {
                "total_conversations": self.total_conversations,
                "reminders_triggered": self.reminders_triggered,
                "memory_cleanups": self.memory_cleanups,
                "maintenance_runs": self.maintenance_runs
            },
            "system_health": "good" if self.memory_warnings < 3 else "warning"
        }


# Singleton instance
_stability_manager = None


def get_stability_manager():
    """Get or create stability manager instance."""
    global _stability_manager
    if _stability_manager is None:
        _stability_manager = StabilityManager()
    return _stability_manager