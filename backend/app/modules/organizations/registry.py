from app.modules.discovery import Resource, register

from .models import Branch, Organization
from .schemas import BranchInput, OrganizationInput

register(
    Resource(
        "organizations",
        "Organization structure",
        Organization,
        OrganizationInput,
        "Workspace",
        "parent_id",
    )
)
register(Resource("branches", "Branches", Branch, BranchInput, "Workspace"))
