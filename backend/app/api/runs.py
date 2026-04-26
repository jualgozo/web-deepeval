import json
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Query, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.run import Run
from backend.app.models.dataset import Dataset
from backend.app.models.llm_config import LLMConfig
from backend.app.schemas.run import RunCreate, RunResponse

router = APIRouter(prefix="/api/runs", tags=["Evaluation Runs"])


@router.get("/", response_model=List[RunResponse])
def list_runs(
    dataset_id: Optional[int] = Query(None, description="Filter by dataset ID"),
    config_id: Optional[int] = Query(None, description="Filter by LLM config ID"),
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by status"),
    db: Session = Depends(get_db),
):
    """Retrieve all evaluation runs, with optional filtering."""
    query = db.query(Run)

    if dataset_id is not None:
        query = query.filter(Run.dataset_id == dataset_id)
    if config_id is not None:
        query = query.filter(Run.config_id == config_id)
    if status_filter is not None:
        query = query.filter(Run.status == status_filter)

    runs = query.order_by(Run.created_at.desc()).all()
    return runs


@router.post("/", response_model=RunResponse, status_code=status.HTTP_201_CREATED)
def create_run(
    run_data: RunCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Create a new evaluation run.
    The run starts in 'pending' status and evaluation is triggered as a background task.
    """
    # Validate that the dataset exists
    dataset = db.query(Dataset).filter(Dataset.id == run_data.dataset_id).first()
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dataset with id {run_data.dataset_id} not found",
        )

    # Validate that the LLM config exists
    config = db.query(LLMConfig).filter(LLMConfig.id == run_data.config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"LLM config with id {run_data.config_id} not found",
        )

    # Create the run record
    run = Run(
        dataset_id=run_data.dataset_id,
        config_id=run_data.config_id,
        status="pending",
        metrics_used=run_data.metrics_used,
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    # Schedule evaluation in the background
    from backend.app.database import DATABASE_URL_STR

    background_tasks.add_task(run_evaluation_background, run.id, DATABASE_URL_STR)

    return run


@router.get("/{run_id}", response_model=RunResponse)
def get_run(run_id: int, db: Session = Depends(get_db)):
    """Retrieve a specific evaluation run by ID, including detailed results."""
    run = db.query(Run).filter(Run.id == run_id).first()
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Run with id {run_id} not found",
        )
    return run


@router.delete("/{run_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_run(run_id: int, db: Session = Depends(get_db)):
    """Delete an evaluation run."""
    run = db.query(Run).filter(Run.id == run_id).first()
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Run with id {run_id} not found",
        )

    db.delete(run)
    db.commit()
    return None


def run_evaluation_background(run_id: int, db_url: str):
    """
    Background task wrapper that creates its own DB session.
    This is necessary because background tasks run outside the request cycle.
    """
    from backend.app.services.eval_engine import run_evaluation

    try:
        run_evaluation(run_id, db_url)
    except Exception as e:
        # If the background task itself fails, we need to at least try to update the run status
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker

        engine = create_engine(db_url, connect_args={"check_same_thread": False})
        Session = sessionmaker(bind=engine)
        session = Session()
        try:
            run_record = session.query(Run).filter(Run.id == run_id).first()
            if run_record:
                run_record.status = "failed"
                from datetime import datetime, timezone
                run_record.error_log = f"Background task error: {str(e)}"
                run_record.completed_at = datetime.now(timezone.utc)
                session.commit()
        finally:
            session.close()