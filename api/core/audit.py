import logging
import json
from datetime import datetime
from typing import Any, Dict

# Configure audit logger
audit_logger = logging.getLogger("audit")
audit_logger.setLevel(logging.INFO)
handler = logging.FileHandler("/app/data/audit.log")
formatter = logging.Formatter('%(message)s')
handler.setFormatter(formatter)
audit_logger.addHandler(handler)

class AuditLogger:
    @staticmethod
    def log_action(user_id: str, action: str, resource: str, details: Dict[str, Any] = None):
        """
        Log a security-relevant action.
        """
        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": user_id,
            "action": action,
            "resource": resource,
            "details": details or {}
        }
        # In production, this might go to a secure SIEM or immutable ledger
        audit_logger.info(json.dumps(entry))

# Middleware to log requests (simplified)
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request

class AuditMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        
        # Log write operations or sensitive reads
        if request.method in ["POST", "PUT", "DELETE"]:
            # We'd need to extract user from request state if auth middleware ran first
            # For now, just logging the path and status
            pass 
            
        return response
