import os
import json
import csv
import shutil
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.core.config import settings
from backend.app.models.dataset import Dataset
from backend.app.models.golden_generation import GoldenGeneration
from backend.app.schemas.dataset import DatasetResponse, DatasetCreate
from backend.app.schemas.golden_generation import GoldenGenerationResponse
from backend.app.services.parser import parse_document
from backend.app.services.golden_gen import generate_golden_set

router = APIRouter(prefix="/api/datasets", tags=["Datasets"])


def _detect_dataset_type(filename: str) -> str:
    """Determine the type category based on file extension."""
    ext = Path(filename).suffix.lower()
    if ext in (".csv", ".json", ".jsonl"):
        return "upload"
    if ext in (".pdf", ".md", ".docx", ".txt"):
        return "upload"
    return "upload"


def _save_and_create_dataset(
    file_path: Path,
    original_name: str,
    description: Optional[str],
    dataset_type: str,
    db: Session,
) -> Dataset:
    """Persist a Dataset record to the database."""
    dataset = Dataset(
        name=original_name,
        description=description,
        type=dataset_type,
        file_path=str(file_path),
    )
    db.add(dataset)
    db.commit()
    db.refresh(dataset)
    return dataset


@router.get("/", response_model=List[DatasetResponse])
def list_datasets(db: Session = Depends(get_db)):
    """Retrieve all datasets."""
    datasets = db.query(Dataset).order_by(Dataset.created_at.desc()).all()
    return datasets


@router.post("/upload", response_model=DatasetResponse, status_code=status.HTTP_201_CREATED)
async def upload_dataset(
    file: UploadFile = File(...),
    name: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    """
    Upload a dataset file (CSV, JSON, JSONL).
    The file is saved to the data/uploads directory and a Dataset record is created.
    """
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No filename provided",
        )

    ext = Path(file.filename).suffix.lower()
    allowed_extensions = {".csv", ".json", ".jsonl"}
    if ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(allowed_extensions))}",
        )

    # Ensure upload directory exists
    upload_dir = settings.upload_path
    upload_dir.mkdir(parents=True, exist_ok=True)

    # Generate unique filename to prevent overwrites
    dest_path = upload_dir / file.filename
    counter = 1
    while dest_path.exists():
        stem = Path(file.filename).stem
        dest_path = upload_dir / f"{stem}_{counter}{ext}"
        counter += 1

    # Write the uploaded file to disk
    content = await file.read()
    with open(dest_path, "wb") as f:
        f.write(content)

    # Use provided name or fall back to original filename
    dataset_name = name or file.filename
    dataset_type = _detect_dataset_type(file.filename)

    dataset = _save_and_create_dataset(
        file_path=dest_path,
        original_name=dataset_name or dest_path.name,
        description=description,
        dataset_type=dataset_type,
        db=db,
    )
    return dataset


@router.post("/generate-golden", response_model=GoldenGenerationResponse, status_code=status.HTTP_201_CREATED)
async def generate_golden(
    file: UploadFile = File(...),
    llm_config_id: int = Form(...),
    description: Optional[str] = Form(None),
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db),
):
    """
    Upload a document and trigger golden-set generation using DeepEval's Synthesizer.
    Supported document types: PDF, MD, DOCX, TXT, CSV.
    """
    from backend.app.models.llm_config import LLMConfig

    # Verify the LLM config exists
    llm_config = db.query(LLMConfig).filter(LLMConfig.id == llm_config_id).first()
    if not llm_config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"LLM config with id {llm_config_id} not found",
        )

    # Save the uploaded source document
    upload_dir = settings.upload_path
    upload_dir.mkdir(parents=True, exist_ok=True)

    dest_path = upload_dir / file.filename
    content = await file.read()
    with open(dest_path, "wb") as f:
        f.write(content)

    # Parse the document into text
    try:
        extracted_text = parse_document(str(dest_path))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Failed to parse document: {str(exc)}",
        )

    # Kick off golden generation
    try:
        result = generate_golden_set(
            source_text=extracted_text,
            llm_config_id=llm_config_id,
            db=db,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Golden generation failed: {str(exc)}",
        )

    # Create dataset record for the generated golden set
    golden_dataset = Dataset(
        name=f"Golden: {file.filename}",
        description=description or f"Golden set generated from {file.filename}",
        type="golden",
        file_path=result["file_path"],
    )
    db.add(golden_dataset)
    db.commit()
    db.refresh(golden_dataset)

    # Create GoldenGeneration record
    golden_gen = GoldenGeneration(
        source_file=str(dest_path),
        status="completed" if result.get("success") else "failed",
        sample_count=result.get("sample_count", 0),
        llm_config_id=llm_config_id,
        dataset_id=golden_dataset.id,
    )
    db.add(golden_gen)
    db.commit()
    db.refresh(golden_gen)

    return golden_gen


@router.get("/{dataset_id}", response_model=DatasetResponse)
def get_dataset(dataset_id: int, db: Session = Depends(get_db)):
    """Retrieve a specific dataset by ID."""
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dataset with id {dataset_id} not found",
        )
    return dataset


@router.delete("/{dataset_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_dataset(dataset_id: int, db: Session = Depends(get_db)):
    """Delete a dataset and its associated file from disk."""
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dataset with id {dataset_id} not found",
        )

    # Remove the file from disk if it exists
    file_path = Path(dataset.file_path)
    if file_path.exists():
        try:
            file_path.unlink()
        except OSError:
            pass  # best-effort deletion

    db.delete(dataset)
    db.commit()
    return None