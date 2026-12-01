from app.modules.discovery import Resource,register
from .models import Employee,DepartmentMember
from .schemas import EmployeeInput,DepartmentMemberInput
register(Resource("employees","Employees",Employee,EmployeeInput,"People & identity","manager_id"))
register(Resource("department-members","Department assignments",DepartmentMember,DepartmentMemberInput,"People & identity",None))
