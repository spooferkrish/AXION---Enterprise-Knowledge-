from app.modules.discovery import Resource, register

from .models import Workflow, WorkflowStep
from .schemas import WorkflowInput, WorkflowStepInput

register(Resource("workflows", "Business workflows", Workflow, WorkflowInput, "Workflows", None))
register(
    Resource("workflow-steps", "Workflow steps", WorkflowStep, WorkflowStepInput, "Workflows", None)
)
