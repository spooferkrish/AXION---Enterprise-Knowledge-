from app.modules.discovery import Resource,register
from .models import Organization,Branch
from .schemas import OrganizationInput,BranchInput
register(Resource("organizations","Organization structure",Organization,OrganizationInput,"Workspace","parent_id"))
register(Resource("branches","Branches",Branch,BranchInput,"Workspace"))
