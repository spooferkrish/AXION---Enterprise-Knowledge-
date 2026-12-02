from fastapi import FastAPI
from fastapi.responses import JSONResponse
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.api.access_matrix import router as matrix_router
from app.api.approvals import router as approval_router
from app.api.audit import router as audit_router
from app.api.demo import router as demo_router
from app.api.evidence import router as evidence_router
from app.api.hierarchy import router as hierarchy_router
from app.api.report import router as report_router
from app.core.body_limit import BodyLimitMiddleware
from app.core.observability import RequestLogMiddleware
from app.modules import catalog  # noqa: F401
from app.modules.dep.routes import router as dep_router
from app.modules.discovery import resource_router
from app.modules.employees.imports import router as import_router
from app.modules.integrations.routes import router as consent_router
from app.modules.runs.routes import router as run_router
from app.modules.tenants import memberships  # noqa: F401
from app.modules.tenants.routes import router as tenants_router
from app.modules.workflows.routes import router as workflow_router

app = FastAPI(title="AXION Enterprise Discovery", version="0.1.0")
app.include_router(tenants_router)
app.include_router(audit_router)
app.include_router(dep_router)
app.include_router(demo_router)
app.include_router(run_router)
app.include_router(report_router)
app.include_router(evidence_router)
app.include_router(approval_router)
app.include_router(matrix_router)
app.include_router(hierarchy_router)
app.include_router(import_router)
app.include_router(workflow_router)
app.include_router(consent_router)
app.include_router(resource_router())
app.add_middleware(BodyLimitMiddleware)
app.add_middleware(RequestLogMiddleware)
FastAPIInstrumentor.instrument_app(app, excluded_urls="/health")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.exception_handler(IntegrityError)
async def integrity_error(request, error):
    return JSONResponse(
        status_code=409,
        content={
            "detail": "A duplicate value or invalid relationship prevented this change. Reload and check the linked records."
        },
    )


@app.exception_handler(SQLAlchemyError)
async def database_error(request, error):
    return JSONResponse(
        status_code=503,
        content={
            "detail": "The database could not complete this request. Reload to check the result before retrying a change."
        },
    )
