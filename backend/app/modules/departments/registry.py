from app.modules.discovery import Resource, register

from .models import Department
from .schemas import DepartmentInput

register(
    Resource("departments", "Departments", Department, DepartmentInput, "Workspace", "parent_id")
)
