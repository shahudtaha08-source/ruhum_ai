import os
import logging
from automation.action_registry import get_action
from automation.safety import validate_request, handle_confirmation, is_action_approved

logger = logging.getLogger('RuhumAI')

def execute_action(action_name, request_text, confidence, **kwargs):
    """Execute a safe automation action."""
    logger.info(f"Requested action: {action_name}, confidence: {confidence}, request: {request_text}")

    # Validate request
    valid, reason = validate_request(request_text, confidence)
    if not valid:
        logger.warning(f"Action blocked: {reason}")
        return False, reason

    # Check if action approved
    if not is_action_approved(action_name):
        logger.warning(f"Action not approved: {action_name}")
        return False, "Action not in registry"

    # Handle confirmation
    if not handle_confirmation(action_name, request_text):
        logger.info(f"Action cancelled due to confirmation: {action_name}")
        return False, "Confirmation denied"

    action = get_action(action_name)
    if not action:
        return False, "Action metadata missing"

    try:
        if action_name == "open_folder":
            path = kwargs.get("path")
            if not path or not os.path.isdir(path):
                logger.warning(f"Folder path invalid: {path}")
                return False, "Invalid folder path"
            approved_paths = action.get("approved_paths", [])
            normalized_path = os.path.normpath(path)
            if not any(os.path.commonpath([normalized_path, os.path.normpath(approved)]) == os.path.normpath(approved) for approved in approved_paths):
                logger.warning(f"Path not approved: {path}")
                return False, "Path not approved"
            action["callable"](path)
            logger.info(f"Folder opened: {path}")
            return True, "Success"
        else:
            callable_action = action.get("callable")
            if callable(callable_action):
                callable_action(**kwargs)
                logger.info(f"Action executed successfully: {action_name}")
                return True, "Success"
            logger.warning(f"Action callable not found or invalid: {action_name}")
            return False, "Invalid action callable"
    except Exception as e:
        logger.error(f"Action failed: {action_name}, error: {str(e)}")
        return False, f"Execution failed: {str(e)}"