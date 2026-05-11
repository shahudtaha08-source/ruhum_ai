"""
notifications.py — RuhumAI Productivity Module
Lightweight local notifications system.
Offline-only, non-intrusive notifications for reminders and events.
"""

import os
import json
from datetime import datetime
from typing import Optional, List, Dict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTIFICATIONS_LOG = os.path.join(BASE_DIR, "logs", "notifications.log")


def _ensure_log_dir():
    """Ensure logs directory exists."""
    os.makedirs(os.path.dirname(NOTIFICATIONS_LOG), exist_ok=True)


class NotificationManager:
    """Lightweight local notification system."""
    
    # Notification types
    TYPES = {
        "reminder": "⏰ Reminder",
        "task_complete": "✅ Task Completed",
        "task_due": "📋 Task Due Soon",
        "startup_info": "ℹ️ Info",
        "startup_warning": "⚠️ Warning",
        "startup_error": "❌ Error"
    }
    
    # Priority levels
    PRIORITY_LEVELS = {
        "low": 0,
        "normal": 1,
        "high": 2,
        "critical": 3
    }
    
    def __init__(self):
        """Initialize notification manager."""
        _ensure_log_dir()
        self._notifications = []
    
    def notify(
        self,
        message: str,
        notification_type: str = "reminder",
        priority: str = "normal",
        action_url: Optional[str] = None
    ) -> Dict:
        """
        Create a local notification.
        
        Args:
            message: Notification message
            notification_type: Type of notification
            priority: Priority level
            action_url: Optional URL for action
        
        Returns:
            Notification info
        """
        if notification_type not in self.TYPES:
            notification_type = "reminder"
        
        if priority not in self.PRIORITY_LEVELS:
            priority = "normal"
        
        notification = {
            "id": len(self._notifications) + 1,
            "type": notification_type,
            "message": message,
            "priority": priority,
            "action_url": action_url,
            "timestamp": datetime.now().isoformat(),
            "read": False
        }
        
        self._notifications.append(notification)
        self._log_notification(notification)
        
        # Show notification
        self._display_notification(notification)
        
        # Track reminder notifications for statistics
        if notification_type == "reminder":
            try:
                from stability_manager import get_stability_manager
                stability_mgr = get_stability_manager()
                stability_mgr.increment_reminder_triggered()
            except ImportError:
                pass  # Stability manager not available
        
        return notification
    
    def get_unread(self) -> List[Dict]:
        """Get unread notifications."""
        return [n for n in self._notifications if not n.get("read")]
    
    def mark_as_read(self, notification_id: int) -> Dict:
        """Mark notification as read."""
        for n in self._notifications:
            if n["id"] == notification_id:
                n["read"] = True
                return n
        
        return {"error": f"Notification {notification_id} not found"}
    
    def clear_old_notifications(self, days: int = 7) -> Dict:
        """Clear notifications older than specified days."""
        from datetime import timedelta
        
        cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()
        
        original_count = len(self._notifications)
        self._notifications = [
            n for n in self._notifications
            if n.get("timestamp", "") > cutoff_date
        ]
        
        removed = original_count - len(self._notifications)
        
        return {"removed": removed, "remaining": len(self._notifications)}
    
    def get_stats(self) -> Dict:
        """Get notification statistics."""
        return {
            "total": len(self._notifications),
            "unread": len(self.get_unread()),
            "by_type": self._count_by_field("type"),
            "by_priority": self._count_by_field("priority")
        }
    
    def _count_by_field(self, field: str) -> Dict[str, int]:
        """Count notifications by field."""
        counts = {}
        for n in self._notifications:
            value = n.get(field, "unknown")
            counts[value] = counts.get(value, 0) + 1
        return counts
    
    def _log_notification(self, notification: Dict):
        """Log notification to file."""
        try:
            _ensure_log_dir()
            with open(NOTIFICATIONS_LOG, "a", encoding="utf-8") as f:
                f.write(f"[{notification['timestamp']}] {notification['type']}: {notification['message']}\n")
        except Exception as e:
            print(f"Failed to log notification: {e}")
    
    def _display_notification(self, notification: Dict):
        """Display notification to user."""
        # Try platform-native notifications first
        if os.name == 'nt':  # Windows
            self._notify_windows(notification)
        else:
            self._notify_console(notification)
    
    def _notify_windows(self, notification: Dict):
        """Windows notification using winsound or native API."""
        try:
            # Try using winsound for beep
            import winsound
            if notification.get("priority") in ["high", "critical"]:
                # 3 beeps for high priority
                for _ in range(3):
                    winsound.Beep(1000, 200)
            else:
                winsound.Beep(500, 100)
        except (ImportError, Exception):
            # Fallback to console
            self._notify_console(notification)
    
    def _notify_console(self, notification: Dict):
        """Display notification in console."""
        type_str = self.TYPES.get(notification["type"], notification["type"])
        
        # Format based on priority
        if notification.get("priority") in ["high", "critical"]:
            # Use visual separators for important notifications
            print(f"\n{'='*60}")
            print(f"{type_str}")
            print(f"{notification['message']}")
            print(f"{'='*60}\n")
        else:
            print(f"{type_str}: {notification['message']}")


# Module-level singleton
_notification_manager = None

def get_notification_manager() -> NotificationManager:
    """Get or create notification manager singleton."""
    global _notification_manager
    if _notification_manager is None:
        _notification_manager = NotificationManager()
    return _notification_manager
