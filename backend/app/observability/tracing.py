import re
import uuid
from contextvars import ContextVar

trace_id_var: ContextVar[str] = ContextVar('ashkan_trace_id', default='')
_TRACE_RE = re.compile(r'^[0-9a-fA-F]{32}$')


def resolve_trace_id(header: str | None) -> str:
    if header:
        candidate = header.strip()
        if _TRACE_RE.fullmatch(candidate) and candidate != '0' * 32:
            return candidate.lower()
    return uuid.uuid4().hex
