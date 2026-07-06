"""Approval System - User confirmation before destructive actions."""

import asyncio
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from typing import Any

from config.logging_config import logger


class ApprovalAction(Enum):
    """Actions that require approval."""
    DELETE_FILE = "delete_file"
    DELETE_FOLDER = "delete_folder"
    EXECUTE_TERMINAL = "execute_terminal"
    BROWSER_LOGIN = "browser_login"
    GIT_PUSH = "git_push"
    FILE_OVERWRITE = "file_overwrite"
    SYSTEM_COMMAND = "system_command"
    PLUGIN_INSTALL = "plugin_install"
    MODEL_CHANGE = "model_change"


@dataclass
class ApprovalRequest:
    """A request for user approval."""
    request_id: str
    action: ApprovalAction
    description: str
    details: dict[str, Any]
    risk_level: str  # "low", "medium", "high", "critical"
    timestamp: float
    approved: bool | None = None
    user_response: str | None = None


class ApprovalManager:
    """Manages approval requests for destructive actions."""

    def __init__(self, ui_callback: Callable | None = None):
        self.pending_requests: dict[str, ApprovalRequest] = {}
        self.approval_history: list[ApprovalRequest] = []
        self.ui_callback = ui_callback
        self.auto_approve_low_risk = True
        self.policies: dict[ApprovalAction, dict[str, Any]] = {
            ApprovalAction.DELETE_FILE: {"risk": "high", "auto_approve": False},
            ApprovalAction.DELETE_FOLDER: {"risk": "high", "auto_approve": False},
            ApprovalAction.EXECUTE_TERMINAL: {"risk": "high", "auto_approve": False},
            ApprovalAction.BROWSER_LOGIN: {"risk": "medium", "auto_approve": False},
            ApprovalAction.GIT_PUSH: {"risk": "medium", "auto_approve": False},
            ApprovalAction.FILE_OVERWRITE: {"risk": "low", "auto_approve": True},
            ApprovalAction.SYSTEM_COMMAND: {"risk": "critical", "auto_approve": False},
            ApprovalAction.PLUGIN_INSTALL: {"risk": "medium", "auto_approve": False},
            ApprovalAction.MODEL_CHANGE: {"risk": "low", "auto_approve": True},
        }

    def set_ui_callback(self, callback: Callable):
        """Set the UI callback for displaying approval dialogs."""
        self.ui_callback = callback

    def set_policy(self, action: ApprovalAction, auto_approve: bool, risk_level: str = None):
        """Set approval policy for an action."""
        if action in self.policies:
            self.policies[action]["auto_approve"] = auto_approve
            if risk_level:
                self.policies[action]["risk"] = risk_level

    def request_approval(
        self,
        action: ApprovalAction,
        description: str,
        details: dict[str, Any] = None,
        risk_override: str = None
    ) -> ApprovalRequest:
        """Request approval for an action."""
        import time
        import uuid

        request_id = str(uuid.uuid4())[:8]
        policy = self.policies.get(action, {"risk": "medium", "auto_approve": False})
        risk_level = risk_override or policy.get("risk", "medium")
        auto_approve = policy.get("auto_approve", False)

        # Auto-approve low risk if enabled
        if self.auto_approve_low_risk and risk_level == "low" and auto_approve:
            request = ApprovalRequest(
                request_id=request_id,
                action=action,
                description=description,
                details=details or {},
                risk_level=risk_level,
                timestamp=time.time(),
                approved=True,
                user_response="auto_approved"
            )
            self.approval_history.append(request)
            logger.info(f"Auto-approved: {action.value} - {description}")
            return request

        # Create pending request
        request = ApprovalRequest(
            request_id=request_id,
            action=action,
            description=description,
            details=details or {},
            risk_level=risk_level,
            timestamp=time.time()
        )

        self.pending_requests[request_id] = request
        logger.info(f"Approval requested: {action.value} - {description}")

        # Trigger UI callback if available
        if self.ui_callback:
            try:
                self.ui_callback(request)
            except Exception as e:
                logger.error(f"UI callback failed: {e}")

        return request

    def wait_for_approval(self, request_id: str, timeout: float = 300) -> bool:
        """Wait for user approval (blocking)."""
        import time
        start = time.time()

        while request_id in self.pending_requests:
            request = self.pending_requests[request_id]
            if request.approved is not None:
                return request.approved
            if time.time() - request.timestamp > timeout:
                self.deny(request_id, "timeout")
                return False
            time.sleep(0.1)

        request = self.approval_history[-1] if self.approval_history else None
        return request.approved if request else False

    async def async_wait_for_approval(self, request_id: str, timeout: float = 300) -> bool:
        """Wait for user approval (async)."""
        import time

        start = time.time()

        while request_id in self.pending_requests:
            request = self.pending_requests[request_id]
            if request.approved is not None:
                return request.approved
            if time.time() - request.timestamp > timeout:
                self.deny(request_id, "timeout")
                return False
            await asyncio.sleep(0.1)

        # Check history if moved
        for req in reversed(self.approval_history):
            if req.request_id == request_id:
                return req.approved if req.approved is not None else False

        return False

    def approve(self, request_id: str, user_response: str = "approved") -> bool:
        """Approve a pending request."""
        if request_id in self.pending_requests:
            request = self.pending_requests.pop(request_id)
            request.approved = True
            request.user_response = user_response
            self.approval_history.append(request)
            logger.info(f"Approved: {request.action.value} ({request.request_id})")
            return True
        return False

    def deny(self, request_id: str, user_response: str = "denied") -> bool:
        """Deny a pending request."""
        if request_id in self.pending_requests:
            request = self.pending_requests.pop(request_id)
            request.approved = False
            request.user_response = user_response
            self.approval_history.append(request)
            logger.info(f"Denied: {request.action.value} ({request.request_id})")
            return True
        return False

    def get_pending(self) -> list[dict[str, Any]]:
        """Get all pending approval requests."""
        return [
            {
                "request_id": req.request_id,
                "action": req.action.value,
                "description": req.description,
                "details": req.details,
                "risk_level": req.risk_level,
                "timestamp": req.timestamp
            }
            for req in self.pending_requests.values()
        ]

    def get_history(self, limit: int = 50) -> list[dict[str, Any]]:
        """Get approval history."""
        return [
            {
                "request_id": req.request_id,
                "action": req.action.value,
                "description": req.description,
                "details": req.details,
                "risk_level": req.risk_level,
                "timestamp": req.timestamp,
                "approved": req.approved,
                "user_response": req.user_response
            }
            for req in self.approval_history[-limit:]
        ]

    def cancel(self, request_id: str) -> bool:
        """Cancel a pending request."""
        if request_id in self.pending_requests:
            request = self.pending_requests.pop(request_id)
            request.approved = False
            request.user_response = "cancelled"
            self.approval_history.append(request)
            return True
        return False


# Global approval manager
approval_manager = ApprovalManager()


def request_approval(action: str, description: str, details: dict = None, risk: str = None):
    """Request approval for an action."""
    action_enum = ApprovalAction(action) if isinstance(action, str) else action
    return approval_manager.request_approval(action, description, details, risk)


def approve_request(request_id: str) -> bool:
    """Approve a pending request."""
    return approval_manager.approve(request_id)


def deny_request(request_id: str) -> bool:
    """Deny a pending request."""
    return approval_manager.deny(request_id)


def get_pending_approvals():
    """Get all pending approval requests."""
    return approval_manager.get_pending()


def get_approval_history(limit: int = 50):
    """Get approval history."""
    return approval_manager.get_history(limit)


def set_approval_ui_callback(callback):
    """Set the UI callback for approval dialogs."""
    approval_manager.set_ui_callback(callback)


def set_approval_policy(action: str, auto_approve: bool, risk: str = None):
    """Set approval policy for an action."""
    action_enum = ApprovalAction(action) if isinstance(action, str) else action
    approval_manager.set_policy(action_enum, auto_approve, risk)
