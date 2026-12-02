from app.modules.discovery import Resource, register

from .models import GovernancePolicy
from .schemas import GovernancePolicyInput

register(
    Resource(
        "governance-policies",
        "Security & compliance",
        GovernancePolicy,
        GovernancePolicyInput,
        "Governance",
        None,
    )
)
