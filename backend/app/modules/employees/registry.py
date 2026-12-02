from app.modules.discovery import Resource, register

from .models import DepartmentMember, Employee
from .schemas import DepartmentMemberInput, EmployeeInput

register(
    Resource("employees", "Employees", Employee, EmployeeInput, "People & identity", "manager_id")
)
register(
    Resource(
        "department-members",
        "Department assignments",
        DepartmentMember,
        DepartmentMemberInput,
        "People & identity",
        None,
    )
)
