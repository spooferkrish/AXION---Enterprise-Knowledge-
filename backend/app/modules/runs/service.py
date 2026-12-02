import logging
from datetime import datetime, timezone

from app.audit import record
from app.modules.reporting import analyze_inventory, collect_inventory

from .models import DiscoveryRun


def start_run(work):
    run = DiscoveryRun(tenant_id=work.tenant_id, actor_id=work.user.id)
    work.session.add(run)
    work.session.flush()
    return run


def finish_run(work, run, report=None):
    run.completed_at = datetime.now(timezone.utc)
    run.status = "completed" if report is not None else "failed"
    run.report = report or {}
    run.error_message = (
        ""
        if report is not None
        else "Discovery validation failed. Retry or review the application logs."
    )
    record(
        work.session,
        work.user.id,
        work.tenant_id,
        "discovery." + run.status,
        "discovery-runs",
        run.id,
    )
    work.session.flush()


def execute_run(work):
    run = start_run(work)
    try:
        with work.session.begin_nested():
            report = analyze_inventory(*collect_inventory(work))
    except Exception as error:
        logging.getLogger("axion").error("discovery.failed: %s", type(error).__name__)
        finish_run(work, run)
    else:
        finish_run(work, run, report)
    return run
