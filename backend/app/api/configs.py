from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from backend.app.database import get_db
from backend.app.models.llm_config import LLMConfig
from backend.app.schemas.llm_config import (
    LLMConfigCreate,
    LLMConfigUpdate,
    LLMConfigResponse,
)

router = APIRouter(prefix="/api/configs", tags=["LLM Configs"])


@router.get("/", response_model=List[LLMConfigResponse])
def list_configs(db: Session = Depends(get_db)):
    """Retrieve all LLM configurations."""
    configs = db.query(LLMConfig).order_by(LLMConfig.created_at.desc()).all()
    return configs


@router.post("/", response_model=LLMConfigResponse, status_code=status.HTTP_201_CREATED)
def create_config(config_data: LLMConfigCreate, db: Session = Depends(get_db)):
    """Create a new LLM configuration."""
    # If this config is set as default, unset any existing default
    if config_data.is_default:
        db.query(LLMConfig).filter(LLMConfig.is_default == True).update({"is_default": False})

    config = LLMConfig(**config_data.model_dump())
    db.add(config)
    db.commit()
    db.refresh(config)
    return config


@router.get("/{config_id}", response_model=LLMConfigResponse)
def get_config(config_id: int, db: Session = Depends(get_db)):
    """Retrieve a specific LLM configuration by ID."""
    config = db.query(LLMConfig).filter(LLMConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"LLM config with id {config_id} not found",
        )
    return config


@router.put("/{config_id}", response_model=LLMConfigResponse)
def update_config(config_id: int, config_data: LLMConfigUpdate, db: Session = Depends(get_db)):
    """Update an existing LLM configuration."""
    config = db.query(LLMConfig).filter(LLMConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"LLM config with id {config_id} not found",
        )

    update_dict = config_data.model_dump(exclude_unset=True)

    # If setting as default, unset any existing default
    if update_dict.get("is_default"):
        db.query(LLMConfig).filter(LLMConfig.is_default == True).update({"is_default": False})

    for key, value in update_dict.items():
        setattr(config, key, value)

    db.commit()
    db.refresh(config)
    return config


@router.delete("/{config_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_config(config_id: int, db: Session = Depends(get_db)):
    """Delete an LLM configuration."""
    config = db.query(LLMConfig).filter(LLMConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"LLM config with id {config_id} not found",
        )

    db.delete(config)
    db.commit()
    return None