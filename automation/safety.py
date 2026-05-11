import logging
from automation.action_registry import get_action

logger = logging.getLogger('RuhumAI')

BLOCKED_KEYWORDS = [
    "delete", "remove", "format", "shutdown", "restart", "powershell", "cmd", "terminal",
    "execute", "run", "shell", "subprocess", "registry", "admin", "sudo", "elevate"
]

CONFIDENCE_THRESHOLD = 0.8  # Minimum confidence to allow automation

def validate_request(request_text, confidence):
    """Validate automation request."""
    if confidence < CONFIDENCE_THRESHOLD:
        logger.warning(f"Low confidence ({confidence}) for automation request: {request_text}")
        return False, "Confidence too low"

    # Check for blocked keywords
    for keyword in BLOCKED_KEYWORDS:
        if keyword in request_text.lower():
            logger.warning(f"Blocked keyword '{keyword}' in request: {request_text}")
            return False, f"Blocked: contains '{keyword}'"

    return True, "Valid"

def requires_confirmation(action_name):
    """Check if action requires user confirmation."""
    action = get_action(action_name)
    if action:
        return action.get("requires_confirmation", False)
    return False

def handle_confirmation(action_name, request_text):
    """Handle confirmation requirement. For now, log and proceed (no UI)."""
    if requires_confirmation(action_name):
        logger.info(f"Confirmation required for action '{action_name}': {request_text}")
        # In future, could prompt user, but for now assume yes
        return True
    return True

def is_action_approved(action_name):
    """Check if action is in registry."""
    return get_action(action_name) is not None