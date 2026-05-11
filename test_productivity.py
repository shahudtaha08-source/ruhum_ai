#!/usr/bin/env python
"""Quick test of productivity systems."""

print("Testing productivity modules...")

try:
    from productivity import (
        get_reminder_manager,
        get_scheduler,
        get_workspace_manager,
        get_state_manager,
        get_notification_manager
    )
    print("✓ All productivity modules imported successfully")
    
    # Test reminders
    rm = get_reminder_manager()
    print("✓ Reminder manager initialized")
    
    # Test scheduler
    sched = get_scheduler()
    print("✓ Scheduler initialized")
    
    # Test workspaces
    ws = get_workspace_manager()
    ws_list = ws.list_workspaces()
    print(f"✓ Workspace manager initialized ({len(ws_list)} workspaces available)")
    
    # Test state
    sm = get_state_manager()
    mode = sm.get_current_mode()
    print(f"✓ State manager initialized (current mode: {mode['mode']})")
    
    # Test notifications
    nm = get_notification_manager()
    print("✓ Notification manager initialized")
    
    print("\n✅ All productivity systems operational!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
