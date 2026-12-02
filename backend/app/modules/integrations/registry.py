from app.modules.discovery import Resource, register

from .models import Integration
from .schemas import IntegrationInput

register(
    Resource(
        "integrations", "Integration requests", Integration, IntegrationInput, "Applications", None
    )
)
