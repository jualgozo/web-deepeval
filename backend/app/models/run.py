from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime, timezone

from backend.app.database import Base


class Run(Base):
    """Stores an evaluation run — its status, config, and results."""

    __tablename__ = "runs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)
    config_id = Column(Integer, ForeignKey("llm_configs.id"), nullable=False)
    status = Column(String, default="pending")  # pending, running, completed, failed
    overall_score = Column(Float, nullable=True)
    metrics_used = Column(JSON, nullable=True)  # list of metric names
    detailed_results = Column(JSON, nullable=True)  # per-test-case scores and reasons
    error_log = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime, nullable=True)

    # Relationships
    dataset = relationship("Dataset", back_populates="runs")
    config = relationship("LLMConfig", back_populates="runs")

    def __repr__(self) -> str:
        return f"<Run(id={self.id}, status='{self.status}', dataset_id={self.dataset_id})>"