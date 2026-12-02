from app.modules.discovery import Resource, register

from .models import ResourcePermission
from .schemas import ResourcePermissionInput

register(
    Resource(
        "resource-permissions",
        "Resource permissions",
        ResourcePermission,
        ResourcePermissionInput,
        "Identity & access",
        None,
    )
)
