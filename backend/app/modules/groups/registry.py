from app.modules.discovery import Resource, register

from .models import Group, GroupMembership
from .schemas import GroupInput, GroupMembershipInput

register(Resource("groups", "Enterprise groups", Group, GroupInput, "Identity & access", None))
register(
    Resource(
        "group-memberships",
        "Group memberships",
        GroupMembership,
        GroupMembershipInput,
        "Identity & access",
        None,
    )
)
