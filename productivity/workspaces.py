"""
workspaces.py — RuhumAI Productivity Module
Safe workspace launching with approved folders and applications.
Uses existing automation architecture for safety.
"""

import os
from typing import Optional, List, Dict
from automation.safety import validate_request, is_action_approved
from automation.app_control import execute_action

# Predefined safe workspaces
WORKSPACES = {
    "coding": {
        "name": "Coding Workspace",
        "description": "Development environment",
        "folders": [
            os.path.expanduser("~\\Documents\\Projects"),
            os.path.expanduser("~\\OneDrive\\Code"),
        ],
        "apps": ["open_vscode", "open_browser"],
        "focus_mode": "deep-work",
        "browser_tabs": [
            "https://github.com",
            "https://stackoverflow.com",
            "https://docs.python.org"
        ]
    },
    "study": {
        "name": "Study Workspace",
        "description": "Learning and education",
        "folders": [
            os.path.expanduser("~\\Documents\\Learning"),
            os.path.expanduser("~\\OneDrive\\Notes"),
        ],
        "apps": ["open_notepad", "open_browser"],
        "focus_mode": "study",
        "browser_tabs": [
            "https://www.khan-academy.org",
            "https://www.coursera.org"
        ]
    },
    "productivity": {
        "name": "Productivity Workspace",
        "description": "General task and document management",
        "folders": [
            os.path.expanduser("~\\Documents"),
            os.path.expanduser("~\\OneDrive"),
        ],
        "apps": ["open_notepad", "open_calculator", "open_browser"],
        "focus_mode": "productive",
        "browser_tabs": [
            "https://mail.google.com",
            "https://calendar.google.com"
        ]
    }
}


class WorkspaceManager:
    """Manage safe workspace launching."""
    
    def list_workspaces(self) -> List[Dict]:
        """List available workspaces."""
        return [
            {
                "id": ws_id,
                "name": ws.get("name"),
                "description": ws.get("description"),
                "apps": ws.get("apps", []),
                "folders": ws.get("folders", []),
                "focus_mode": ws.get("focus_mode")
            }
            for ws_id, ws in WORKSPACES.items()
        ]
    
    def get_workspace(self, workspace_id: str) -> Optional[Dict]:
        """Get workspace details."""
        if workspace_id not in WORKSPACES:
            return None
        
        ws = WORKSPACES[workspace_id]
        return {
            "id": workspace_id,
            "name": ws.get("name"),
            "description": ws.get("description"),
            "folders": ws.get("folders", []),
            "apps": ws.get("apps", []),
            "focus_mode": ws.get("focus_mode"),
            "browser_tabs": ws.get("browser_tabs", [])
        }
    
    def launch_workspace(
        self,
        workspace_id: str,
        open_folders: bool = True,
        launch_apps: bool = True
    ) -> Dict:
        """
        Launch a workspace.
        
        Args:
            workspace_id: Workspace to launch
            open_folders: Open folders in explorer
            launch_apps: Launch associated applications
        
        Returns:
            Launch result with status and actions taken
        """
        if workspace_id not in WORKSPACES:
            return {"error": f"Workspace '{workspace_id}' not found"}
        
        ws = WORKSPACES[workspace_id]
        results = {
            "workspace": workspace_id,
            "name": ws.get("name"),
            "opened_folders": [],
            "launched_apps": [],
            "failed_actions": [],
            "focus_mode": ws.get("focus_mode")
        }
        
        # Open folders
        if open_folders:
            for folder in ws.get("folders", []):
                if os.path.isdir(folder):
                    success, message = execute_action(
                        "open_folder",
                        f"Open workspace folder {folder}",
                        0.95,
                        path=folder
                    )
                    if success:
                        results["opened_folders"].append(folder)
                    else:
                        results["failed_actions"].append({
                            "action": "open_folder",
                            "path": folder,
                            "error": message
                        })

        # Launch applications
        if launch_apps:
            for app in ws.get("apps", []):
                if is_action_approved(app):
                    success, message = execute_action(
                        app,
                        f"Launch workspace application {app}",
                        0.95
                    )
                    if success:
                        results["launched_apps"].append(app)
                    else:
                        results["failed_actions"].append({
                            "action": app,
                            "error": message
                        })

        # Open browser tabs if configured and browser app is allowed
        browser_tabs = ws.get("browser_tabs", [])
        if browser_tabs and is_action_approved("open_browser"):
            for tab in browser_tabs:
                success, message = execute_action(
                    "open_browser",
                    f"Open workspace browser tab {tab}",
                    0.95,
                    url=tab
                )
                if success:
                    results.setdefault("opened_tabs", []).append(tab)
                else:
                    results["failed_actions"].append({
                        "action": "open_browser",
                        "url": tab,
                        "error": message
                    })

        return results
    
    def add_custom_workspace(
        self,
        workspace_id: str,
        name: str,
        description: str,
        folders: List[str],
        apps: List[str],
        focus_mode: str = "default"
    ) -> Dict:
        """
        Add a custom workspace (dynamic, not persisted).
        
        Note: Custom workspaces are not persisted to disk for security.
        They're created for the session only.
        """
        # Validate apps are safe
        invalid_apps = [app for app in apps if not is_action_approved(app)]
        if invalid_apps:
            return {"error": f"Invalid applications: {invalid_apps}"}
        
        # Validate folders exist
        invalid_folders = [f for f in folders if not os.path.isdir(f)]
        if invalid_folders:
            return {"error": f"Invalid folders: {invalid_folders}"}
        
        # Add to runtime workspaces
        WORKSPACES[workspace_id] = {
            "name": name,
            "description": description,
            "folders": folders,
            "apps": apps,
            "focus_mode": focus_mode,
            "custom": True
        }
        
        return {
            "created": workspace_id,
            "name": name,
            "note": "Custom workspace created for this session only"
        }
    
    def get_stats(self) -> Dict:
        """Get workspace statistics."""
        return {
            "total_workspaces": len(WORKSPACES),
            "default_workspaces": len([w for w in WORKSPACES.values() if not w.get("custom")]),
            "focus_modes": list(set(w.get("focus_mode") for w in WORKSPACES.values())),
            "total_approved_apps": sum(
                len(w.get("apps", [])) for w in WORKSPACES.values()
            )
        }


# Module-level singleton
_workspace_manager = None

def get_workspace_manager() -> WorkspaceManager:
    """Get or create workspace manager singleton."""
    global _workspace_manager
    if _workspace_manager is None:
        _workspace_manager = WorkspaceManager()
    return _workspace_manager
