from app.modules.discovery import Resource, register

from .models import EnterpriseRole, EnterpriseRoleAssignment
from .schemas import EnterpriseRoleAssignmentInput, EnterpriseRoleInput

register(
    Resource(
        "enterprise-roles",
        "Enterprise roles",
        EnterpriseRole,
        EnterpriseRoleInput,
        "Identity & access",
        None,
    )
)
register(
    Resource(
        "enterprise-role-assignments",
        "Enterprise role assignments",
        EnterpriseRoleAssignment,
        EnterpriseRoleAssignmentInput,
        "Identity & access",
        None,
    )
)
