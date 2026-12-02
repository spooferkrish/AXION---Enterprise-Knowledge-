from app.modules.discovery import Resource, register

from .models import DataSource
from .schemas import DataSourceInput

register(
    Resource("data-sources", "Data sources", DataSource, DataSourceInput, "Data sources", None)
)
