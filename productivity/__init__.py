"""
productivity/__init__.py — RuhumAI Productivity Module
Exports all productivity managers for easy access.
"""

from productivity.reminders import ReminderManager, get_reminder_manager
from productivity.scheduler import Scheduler, get_scheduler
from productivity.workspaces import WorkspaceManager, get_workspace_manager
from productivity.state_manager import StateManager, get_state_manager
from productivity.notifications import NotificationManager, get_notification_manager

__all__ = [
    # Classes
    "ReminderManager",
    "Scheduler",
    "WorkspaceManager",
    "StateManager",
    "NotificationManager",
    # Singletons
    "get_reminder_manager",
    "get_scheduler",
    "get_workspace_manager",
    "get_state_manager",
    "get_notification_manager",
]
