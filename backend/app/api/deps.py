"""Compatibility exports for API modules using the legacy ``app.api.deps`` path."""
from backend.app.core.security import get_current_user, require_admin

__all__ = ['get_current_user', 'require_admin']
