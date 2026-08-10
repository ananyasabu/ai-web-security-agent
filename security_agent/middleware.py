# security_agent/middleware.py

from ml_engine.inference_engine import InferenceEngine
from alerts.session_manager import session_manager
import urllib.parse

engine = InferenceEngine()

async def security_middleware(request, call_next):
    """
    This middleware is now only used for the dashboard routes.
    For proxy routes, security checks are handled separately in agent_server.py
    """
    return await call_next(request)
