"""Evaluation engine service.

Runs DeepEval metrics on a dataset using a specified LLM configuration,
updating the run record with results.
"""

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.models.run import Run
from backend.app.models.dataset import Dataset
from backend.app.models.llm_config import LLMConfig


# Map of available metric names to their DeepEval classes
METRIC_MAP = {
    "faithfulness": "FaithfulnessMetric",
    "answer_relevancy": "AnswerRelevancyMetric",
    "contextual_precision": "ContextualPrecisionMetric",
    "contextual_recall": "ContextualRecallMetric",
    "contextual_relevancy": "ContextualRelevancyMetric",
    "hallucination": "HallucinationMetric",
    "toxicity": "ToxicityMetric",
    "bias": "BiasMetric",
    "geval": "GEvalMetric",
}


def run_evaluation(run_id: int, db_url: str) -> None:
    """
    Execute an evaluation run identified by run_id.

    This function is designed to be called as a background task.
    It creates its own database session to avoid issues with request-scoped sessions.

    Flow:
        1. Set run status to 'running'
        2. Load the LLM config and dataset
        3. Parse the dataset file (CSV or JSON)
        4. Configure the LLM model
        5. Execute each requested metric
        6. Compute an overall score
        7. Store results and set status to 'completed' (or 'failed' on error)

    Args:
        run_id: The ID of the Run record to evaluate.
        db_url: SQLAlchemy database URL for creating a new session.
    """
    engine = create_engine(db_url, connect_args={"check_same_thread": False})
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()

    try:
        run = session.query(Run).filter(Run.id == run_id).first()
        if not run:
            return  # Run was deleted before evaluation started

        # Mark as running
        run.status = "running"
        session.commit()

        # Load related records
        dataset = session.query(Dataset).filter(Dataset.id == run.dataset_id).first()
        config = session.query(LLMConfig).filter(LLMConfig.id == run.config_id).first()

        if not dataset or not config:
            run.status = "failed"
            run.error_log = "Dataset or LLM config not found"
            run.completed_at = datetime.now(timezone.utc)
            session.commit()
            return

        # Configure LLM environment variables
        _configure_llm_env(config)

        # Load dataset content
        test_cases = _load_dataset(dataset.file_path)

        if not test_cases:
            run.status = "failed"
            run.error_log = "Dataset is empty or could not be loaded"
            run.completed_at = datetime.now(timezone.utc)
            session.commit()
            return

        # Create the DeepEval model instance
        model = _create_model(config)

        # Determine which metrics to run
        metrics_to_run = run.metrics_used or []
        if not metrics_to_run:
            # Default metrics if none specified
            metrics_to_run = [
                "faithfulness",
                "answer_relevancy",
                "contextual_precision",
                "contextual_recall",
                "contextual_relevancy",
            ]

        # Initialize metric instances
        metric_instances = _create_metrics(metrics_to_run, model)

        # Execute evaluation
        results = _execute_metrics(test_cases, metric_instances)

        # Compute overall score
        overall_score = _compute_overall_score(results)

        # Update the run record
        run.status = "completed"
        run.overall_score = overall_score
        run.detailed_results = results
        run.completed_at = datetime.now(timezone.utc)
        session.commit()

    except Exception as exc:
        # Mark the run as failed
        try:
            run = session.query(Run).filter(Run.id == run_id).first()
            if run:
                run.status = "failed"
                run.error_log = str(exc)
                run.completed_at = datetime.now(timezone.utc)
                session.commit()
        except Exception:
            session.rollback()
    finally:
        session.close()


def _configure_llm_env(config: LLMConfig) -> None:
    """Set environment variables for the LLM provider."""
    provider = config.provider.lower()

    if provider == "openai":
        if config.api_key:
            os.environ["OPENAI_API_KEY"] = config.api_key
        if config.base_url:
            os.environ["OPENAI_API_BASE"] = config.base_url
    elif provider == "anthropic":
        if config.api_key:
            os.environ["ANTHROPIC_API_KEY"] = config.api_key
    elif provider == "gemini":
        if config.api_key:
            os.environ["GOOGLE_API_KEY"] = config.api_key

    if config.base_url and provider in ("ollama", "local"):
        os.environ["OPENAI_API_KEY"] = config.api_key or "ollama"
        os.environ["OPENAI_API_BASE"] = config.base_url


def _create_model(config: LLMConfig):
    """Create a DeepEval-compatible model instance from an LLMConfig."""
    provider = config.provider.lower()

    try:
        if provider == "openai":
            from deepeval.models import OpenAIModel
            return OpenAIModel(
                model=config.model_name or "gpt-4o",
                api_key=config.api_key,
                base_url=config.base_url,
            )
        elif provider == "anthropic":
            from deepeval.models import AnthropicModel
            return AnthropicModel(
                model=config.model_name or "claude-3-opus-20240229",
                api_key=config.api_key,
            )
        elif provider == "ollama":
            from deepeval.models import OllamaModel
            return OllamaModel(
                model_name=config.model_name or "llama3",
                base_url=config.base_url or "http://localhost:11434",
            )
        else:
            # Fallback to OpenAI-compatible
            from deepeval.models import OpenAIModel
            return OpenAIModel(
                model=config.model_name,
                api_key=config.api_key or "not-needed",
                base_url=config.base_url,
            )
    except Exception:
        return None


def _create_metrics(metric_names: list[str], model=None) -> list:
    """Instantiate DeepEval metric objects by name."""
    metrics = []

    for name in metric_names:
        try:
            metric = _instantiate_metric(name.lower().replace("-", "_").replace(" ", "_"), model)
            if metric is not None:
                metrics.append((name, metric))
        except Exception:
            # Skip metrics that can't be instantiated
            continue

    return metrics


def _instantiate_metric(name: str, model=None):
    """Instantiate a single DeepEval metric by name."""
    try:
        if name == "faithfulness":
            from deepeval.metrics import FaithfulnessMetric
            kwargs = {}
            if model:
                kwargs["model"] = model
            return FaithfulnessMetric(**kwargs)

        elif name in ("answer_relevancy", "answer_relevance"):
            from deepeval.metrics import AnswerRelevancyMetric
            kwargs = {}
            if model:
                kwargs["model"] = model
            return AnswerRelevancyMetric(**kwargs)

        elif name in ("contextual_precision", "context_precision"):
            from deepeval.metrics import ContextualPrecisionMetric
            kwargs = {}
            if model:
                kwargs["model"] = model
            return ContextualPrecisionMetric(**kwargs)

        elif name in ("contextual_recall", "context_recall"):
            from deepeval.metrics import ContextualRecallMetric
            kwargs = {}
            if model:
                kwargs["model"] = model
            return ContextualRecallMetric(**kwargs)

        elif name in ("contextual_relevancy", "context_relevancy"):
            from deepeval.metrics import ContextualRelevancyMetric
            kwargs = {}
            if model:
                kwargs["model"] = model
            return ContextualRelevancyMetric(**kwargs)

        elif name == "hallucination":
            from deepeval.metrics import HallucinationMetric
            kwargs = {}
            if model:
                kwargs["model"] = model
            return HallucinationMetric(**kwargs)

        elif name == "toxicity":
            from deepeval.metrics import ToxicityMetric
            kwargs = {}
            if model:
                kwargs["model"] = model
            return ToxicityMetric(**kwargs)

        elif name == "bias":
            from deepeval.metrics import BiasMetric
            kwargs = {}
            if model:
                kwargs["model"] = model
            return BiasMetric(**kwargs)

        elif name == "geval":
            from deepeval.metrics import GEvalMetric
            kwargs = {}
            if model:
                kwargs["model"] = model
            return GEvalMetric(**kwargs)

        else:
            return None

    except ImportError:
        return None
    except TypeError:
        # Metric constructor doesn't accept model parameter
        return None
    except Exception:
        return None


def _load_dataset(file_path: str) -> list[dict]:
    """
    Load test cases from a dataset file (JSON or CSV).

    Returns a list of dicts, each with keys:
        - input (str): The question/prompt
        - actual_output (str): The LLM's response
        - expected_output (str, optional): The reference answer
        - context (list[str], optional): Context documents
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found: {file_path}")

    ext = path.suffix.lower()

    if ext == ".json":
        return _load_json(path)
    elif ext == ".jsonl":
        return _load_jsonl(path)
    elif ext == ".csv":
        return _load_csv(path)
    else:
        raise ValueError(f"Unsupported dataset format: {ext}")


def _load_json(path: Path) -> list[dict]:
    """Load test cases from a JSON file."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Handle both list and dict with items key
    if isinstance(data, dict):
        items = data.get("test_cases", data.get("items", [data]))
    else:
        items = data

    test_cases = []
    for item in items:
        tc = {
            "input": item.get("input", ""),
            "actual_output": item.get("actual_output", ""),
            "expected_output": item.get("expected_output", ""),
            "context": item.get("context", []),
        }
        # Ensure context is a list
        if isinstance(tc["context"], str):
            tc["context"] = [tc["context"]]
        test_cases.append(tc)

    return test_cases


def _load_jsonl(path: Path) -> list[dict]:
    """Load test cases from a JSONL (JSON Lines) file."""
    test_cases = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                item = json.loads(line)
                tc = {
                    "input": item.get("input", ""),
                    "actual_output": item.get("actual_output", ""),
                    "expected_output": item.get("expected_output", ""),
                    "context": item.get("context", []),
                }
                if isinstance(tc["context"], str):
                    tc["context"] = [tc["context"]]
                test_cases.append(tc)
    return test_cases


def _load_csv(path: Path) -> list[dict]:
    """Load test cases from a CSV file."""
    import csv as csv_module

    test_cases = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv_module.DictReader(f)
        for row in reader:
            # Handle possible column name variations
            tc = {
                "input": row.get("input") or row.get("question") or row.get("prompt", ""),
                "actual_output": row.get("actual_output") or row.get("output") or row.get("answer", ""),
                "expected_output": row.get("expected_output") or row.get("reference") or row.get("ground_truth", ""),
                "context": [],
            }
            # Context may be in a single column or multiple columns
            context_val = row.get("context") or row.get("contexts", "")
            if context_val:
                tc["context"] = [c.strip() for c in context_val.split("|") if c.strip()]

            test_cases.append(tc)
    return test_cases


def _execute_metrics(test_cases: list[dict], metrics: list[tuple]) -> list[dict]:
    """
    Execute each metric on each test case and collect results.

    Returns a list of result dicts, one per test case, with metric scores.
    """
    from deepeval.test_case import LLMTestCase

    results = []

    for idx, tc_data in enumerate(test_cases):
        test_case = LLMTestCase(
            input=tc_data.get("input", ""),
            actual_output=tc_data.get("actual_output", ""),
            expected_output=tc_data.get("expected_output", None),
            context=tc_data.get("context", None),
        )

        case_result = {
            "test_case_index": idx,
            "input": tc_data.get("input", ""),
            "actual_output": tc_data.get("actual_output", ""),
            "metric_scores": [],
        }

        for metric_name, metric_instance in metrics:
            try:
                metric_instance.measure(test_case)
                case_result["metric_scores"].append({
                    "metric": metric_name,
                    "score": round(metric_instance.score, 4) if metric_instance.score is not None else 0.0,
                    "reason": getattr(metric_instance, "reason", "") or "",
                    "success": metric_instance.is_successful() if hasattr(metric_instance, "is_successful") else False,
                })
            except Exception as exc:
                case_result["metric_scores"].append({
                    "metric": metric_name,
                    "score": 0.0,
                    "reason": f"Error: {str(exc)}",
                    "success": False,
                })

        results.append(case_result)

    return results


def _compute_overall_score(results: list[dict]) -> float:
    """
    Compute an overall score from all metric scores across all test cases.

    Uses a simple average of all individual metric scores.
    """
    all_scores = []
    for case in results:
        for ms in case.get("metric_scores", []):
            score = ms.get("score", 0.0)
            if score is not None:
                all_scores.append(float(score))

    if not all_scores:
        return 0.0

    return round(sum(all_scores) / len(all_scores), 4)