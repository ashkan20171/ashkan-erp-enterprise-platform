"""AshkanERP backend package.

The application historically supports both ``backend.app`` and ``app`` import
styles. Alias the package once so SQLAlchemy models are never imported twice
under two module names (which would register duplicate tables in MetaData).
"""
import sys

sys.modules.setdefault('app', sys.modules[__name__])
