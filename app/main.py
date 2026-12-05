"""
CARBON PLATFORM - DAY 16
STEP 2: ADD DATA WEB APPLICATION

Local prototype:
- Tree registration form
- Tree measurement form
- FastAPI validation previews

IMPORTANT:
- No database writes
- No approval actions
- No production authentication
- Local testing only
"""

import math
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field


BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="Carbon Platform - Add Data",
    description="Day 16 local data entry prototype",
    version="0.1.0"
)

templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)


# ==========================================
# 1. DATA MODELS
# ==========================================

class TreePreview(BaseModel):

    plot_id: int = Field(gt=0)

    species_id: int = Field(gt=0)

    tree_tag: Optional[str] = Field(
        default=None,
        max_length=100
    )

    planted_on: Optional[date] = None

    approximate_age_years: Optional[float] = Field(
        default=None,
        ge=0
    )


class MeasurementPreview(BaseModel):

    tree_id: int = Field(gt=0)

    measured_at: datetime

    dbh_cm: Optional[float] = Field(
        default=None,
        gt=0
    )

    height_m: Optional[float] = Field(
        default=None,
        gt=0
    )

    collected_by: Optional[str] = Field(
        default=None,
        max_length=200
    )

    notes: Optional[str] = None


# ==========================================
# 2. HOME AND HEALTH ENDPOINTS
# ==========================================

@app.get("/", response_class=HTMLResponse)
def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="add_data.html",
        context={
            "app_name": "Carbon Platform",
            "module_name": "Add Data"
        }
    )


@app.get("/health")
def health():

    return {
        "status": "ok",
        "module": "add_data",
        "mode": "LOCAL_PREVIEW_ONLY",
        "database_writes_enabled": False
    }


# ==========================================
# 3. TREE PREVIEW
# ==========================================

@app.post("/api/preview/tree")
def preview_tree(payload: TreePreview):

    if (
        payload.approximate_age_years is not None
        and not math.isfinite(
            payload.approximate_age_years
        )
    ):
        raise HTTPException(
            status_code=422,
            detail="Tree age must be finite"
        )

    return {
        "status": "VALIDATED_PREVIEW_ONLY",
        "record_type": "tree",
        "database_saved": False,
        "foreign_keys_verified": False,
        "approval_status": "NOT_SUBMITTED",
        "data": jsonable_encoder(payload)
    }


# ==========================================
# 4. MEASUREMENT PREVIEW
# ==========================================

@app.post("/api/preview/measurement")
def preview_measurement(
    payload: MeasurementPreview
):

    if payload.measured_at.utcoffset() is None:
        raise HTTPException(
            status_code=422,
            detail=(
                "Measurement timestamp must "
                "include a timezone"
            )
        )

    if (
        payload.dbh_cm is None
        and payload.height_m is None
    ):
        raise HTTPException(
            status_code=422,
            detail=(
                "Provide at least DBH "
                "or height"
            )
        )

    for name in ("dbh_cm", "height_m"):

        value = getattr(payload, name)

        if (
            value is not None
            and not math.isfinite(value)
        ):
            raise HTTPException(
                status_code=422,
                detail=f"{name} must be finite"
            )

    return {
        "status": "VALIDATED_PREVIEW_ONLY",
        "record_type": "measurement",
        "database_saved": False,
        "foreign_keys_verified": False,
        "approval_status": "NOT_SUBMITTED",
        "data": jsonable_encoder(payload)
    }
# ==========================================
# DAY 16 - STEP 3: CSV BULK UPLOAD
# ==========================================

from app.bulk_upload import build_upload_router

app.include_router(
    build_upload_router(
        TreePreview,
        MeasurementPreview
    )
)
# ==========================================
# DAY 16 - STEP 4: ADVANCED VALIDATION
# ==========================================

from app.advanced_validation import build_advanced_router

app.include_router(
    build_advanced_router(
        TreePreview,
        MeasurementPreview
    )
)
# ==========================================
# DAY 16 - APPROVAL WORKFLOW API
# ==========================================

from app.workflow_api import build_workflow_router

app.include_router(
    build_workflow_router(
        TreePreview,
        MeasurementPreview
    )
)
# ==========================================
# DAY 16 - WORKFLOW WEB INTERFACE
# ==========================================

from pathlib import Path
from fastapi.responses import FileResponse

@app.get("/workflow", include_in_schema=False)
def workflow_page():

    html_file = (
        Path(__file__).resolve().parent
        / "templates"
        / "workflow.html"
    )

    return FileResponse(html_file)
# ==========================================
# DAY 17 - TREES MODULE
# ==========================================

from app.trees_api import router as trees_router

app.include_router(trees_router)
# ==========================================
# DAY 17 - TREE REGISTRY WEBPAGE
# ==========================================

from pathlib import Path
from fastapi.responses import FileResponse


@app.get("/trees", include_in_schema=False)
def trees_page():

    html_file = (
        Path(__file__).resolve().parent
        / "templates"
        / "trees.html"
    )

    return FileResponse(html_file)
# ==========================================
# DAY 17 - TREE LOCATION MAP API
# ==========================================

from app.tree_map_api import router as tree_map_router

app.include_router(tree_map_router)
# ==========================================
# DAY 17 - INTERACTIVE TREE MAP PAGE
# ==========================================

from pathlib import Path
from fastapi.responses import FileResponse


@app.get("/tree-map", include_in_schema=False)
def tree_map_page():

    html_file = (
        Path(__file__).resolve().parent
        / "templates"
        / "tree_map.html"
    )

    return FileResponse(html_file)
# ==========================================
# DAY 17 - PER-TREE CO2 RESULTS API
# ==========================================

from app.tree_results_api import router as tree_results_router

app.include_router(tree_results_router)
# ==========================================
# DAY 18 - DISTRICT DASHBOARD API
# ==========================================

from app.district_summary_api import (
    router as district_summary_router
)

app.include_router(district_summary_router)
# ==========================================
# DAY 18 - DISTRICT DASHBOARD WEBPAGE
# ==========================================

from pathlib import Path
from fastapi.responses import FileResponse


@app.get("/district-dashboard", include_in_schema=False)
def district_dashboard_page():

    html_file = (
        Path(__file__).resolve().parent
        / "templates"
        / "district_dashboard.html"
    )

    return FileResponse(html_file)
# ==========================================
# DAY 18 - SCENARIO PLANNER API
# ==========================================

from app.scenario_planner_api import (
    router as scenario_planner_router
)

app.include_router(scenario_planner_router)
# ==========================================
# DAY 18 - SCENARIO PLANNER WEBPAGE
# ==========================================

from pathlib import Path
from fastapi.responses import FileResponse


@app.get("/scenario-planner", include_in_schema=False)
def scenario_planner_page():

    html_file = (
        Path(__file__).resolve().parent
        / "templates"
        / "scenario_planner.html"
    )

    return FileResponse(html_file)  
# ==========================================
# DAY 18 - GHG OBSERVATIONS API
# ==========================================

from app.ghg_observations_api import (
    router as ghg_observations_router
)

app.include_router(ghg_observations_router)