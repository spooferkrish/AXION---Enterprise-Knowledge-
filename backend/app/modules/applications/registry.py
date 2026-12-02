from app.modules.discovery import Resource, register

from .models import Application, ApplicationOwner
from .schemas import ApplicationInput, ApplicationOwnerInput

register(
    Resource("applications", "Applications", Application, ApplicationInput, "Applications", None)
)
register(
    Resource(
        "application-owners",
        "Application owners",
        ApplicationOwner,
        ApplicationOwnerInput,
        "Applications",
        None,
    )
)
