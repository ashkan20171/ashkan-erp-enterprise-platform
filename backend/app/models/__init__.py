import sys
sys.modules.setdefault("app.models", sys.modules[__name__])

from backend.app.models.user import User
from backend.app.models.audit import AuditLog
from backend.app.models import bpm_intelligence_advanced  # noqa: F401
from backend.app.models import bpm_optimization  # noqa: F401

from backend.app.models import process_mining  # noqa: F401
from backend.app.models import ai_operations  # noqa: F401

from backend.app.models import ai_autonomy
from backend.app.models import ai_governance  # noqa: F401

from backend.app.models import ai_lifecycle  # noqa: F401
from backend.app.models import ai_mlops  # noqa: F401

from backend.app.models import ai_experiments  # noqa: F401

from backend.app.models import ai_serving  # noqa: F401

from backend.app.models import ai_serving_reliability  # noqa: F401

from backend.app.models import ai_global_traffic  # noqa: F401
from backend.app.models.ai_global_load_balancing import AIGlobalLBPolicy, AIGlobalRoutingDecision

from backend.app.models import ai_edge_gateway  # noqa: F401

from backend.app.models import ai_edge_optimization  # noqa: F401

from backend.app.models import ai_self_healing  # noqa: F401

from backend.app.models import ai_resilience  # noqa: F401

from backend.app.models import disaster_recovery_orchestrator  # noqa: F401

from backend.app.models import dr_staging_adapter  # noqa: F401
from backend.app.models import dr_validation  # noqa: F401
from backend.app.models import dr_intelligence  # noqa: F401
from backend.app.models import dr_runbook  # noqa: F401
from backend.app.models import dr_execution  # noqa: F401
