"""
backup_manager.py — RuhumAI Backup/Recovery Module
Lightweight JSON/ZIP-based backup and recovery for critical data.
No cloud services, offline-only, rollback-safe.
"""

import os
import json
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

BASE_DIR = Path(__file__).parent
BACKUP_DIR = BASE_DIR / "backups"
MEMORY_DIR = BASE_DIR / "memory"

# Files to backup
BACKUP_FILES = [
    "memory/chat_memory.json",
    "memory/assistant_memory.json", 
    "memory/tasks.json",
    "memory/reminders.json",
    "memory/schedules.json",
    "memory/knowledge_memory.json",
    "frontend/script.js",  # For settings persistence
]

class BackupManager:
    """Lightweight backup and recovery manager."""
    
    def __init__(self):
        self.backup_dir = BACKUP_DIR
        self.backup_dir.mkdir(exist_ok=True)
    
    def create_backup(self, name: Optional[str] = None) -> Dict[str, Any]:
        """Create a ZIP backup of critical data files."""
        if name is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name = f"backup_{timestamp}"
        
        zip_path = self.backup_dir / f"{name}.zip"
        
        try:
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file_path in BACKUP_FILES:
                    full_path = BASE_DIR / file_path
                    if full_path.exists():
                        # Store with relative path
                        zipf.write(full_path, file_path)
                
                # Add metadata
                metadata = {
                    "created_at": datetime.now().isoformat(),
                    "version": "1.0",
                    "files_backed_up": BACKUP_FILES
                }
                zipf.writestr("backup_metadata.json", json.dumps(metadata, indent=2))
            
            return {
                "success": True,
                "backup_path": str(zip_path),
                "size_mb": round(zip_path.stat().st_size / (1024 * 1024), 2)
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def list_backups(self) -> List[Dict[str, Any]]:
        """List available backup files."""
        backups = []
        
        for zip_path in self.backup_dir.glob("*.zip"):
            try:
                with zipfile.ZipFile(zip_path, 'r') as zipf:
                    if "backup_metadata.json" in zipf.namelist():
                        with zipf.open("backup_metadata.json") as f:
                            metadata = json.load(f)
                        
                        backups.append({
                            "name": zip_path.stem,
                            "path": str(zip_path),
                            "created_at": metadata.get("created_at"),
                            "size_mb": round(zip_path.stat().st_size / (1024 * 1024), 2),
                            "version": metadata.get("version", "unknown")
                        })
            except Exception:
                # Corrupted backup, include basic info
                backups.append({
                    "name": zip_path.stem,
                    "path": str(zip_path),
                    "created_at": "unknown",
                    "size_mb": round(zip_path.stat().st_size / (1024 * 1024), 2),
                    "corrupted": True
                })
        
        # Sort by creation date (newest first)
        backups.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return backups
    
    def restore_backup(self, backup_name: str, dry_run: bool = False) -> Dict[str, Any]:
        """Restore from a backup ZIP file."""
        zip_path = self.backup_dir / f"{backup_name}.zip"
        
        if not zip_path.exists():
            return {"success": False, "error": f"Backup {backup_name} not found"}
        
        try:
            restored_files = []
            errors = []
            
            with zipfile.ZipFile(zip_path, 'r') as zipf:
                for file_path in BACKUP_FILES:
                    if file_path in zipf.namelist():
                        full_path = BASE_DIR / file_path
                        
                        if dry_run:
                            restored_files.append(file_path)
                            continue
                        
                        try:
                            # Create backup of current file
                            if full_path.exists():
                                backup_path = full_path.with_suffix(".backup")
                                full_path.rename(backup_path)
                            
                            # Extract new file
                            zipf.extract(file_path, BASE_DIR)
                            restored_files.append(file_path)
                            
                        except Exception as e:
                            errors.append(f"Failed to restore {file_path}: {e}")
            
            return {
                "success": True,
                "restored_files": restored_files,
                "errors": errors,
                "dry_run": dry_run
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def cleanup_old_backups(self, keep_count: int = 5) -> int:
        """Remove old backups, keeping only the most recent ones."""
        backups = self.list_backups()
        
        if len(backups) <= keep_count:
            return 0
        
        removed = 0
        for backup in backups[keep_count:]:
            try:
                Path(backup["path"]).unlink()
                removed += 1
            except Exception:
                pass
        
        return removed


# Singleton instance
_backup_manager = None

def get_backup_manager():
    """Get or create backup manager instance."""
    global _backup_manager
    if _backup_manager is None:
        _backup_manager = BackupManager()
    return _backup_manager