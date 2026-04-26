"""Golden-set generation service.

Uses DeepEval's Synthesizer to generate QA pairs from source text.
"""

import json
import csv
from pathlib import Path
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.models.llm_config import LLMConfig


def generate_golden_set(source_text: str, llm_config_id: int, db: Session) -> dict:
    """
    Generate a golden evaluation set from source text using DeepEval's Synthesizer.

    The Synthesizer creates question-answer pairs from the provided text,
    which can then be used as evaluation test cases.

    Args:
        source_text: The extracted text content from a document.
        llm_config_id: ID of the LLM configuration to use for generation.
        db: Active database session.

    Returns:
        Dictionary with keys:
            - success (bool): Whether generation succeeded
            - file_path (str): Path to the saved golden set file
            - sample_count (int): Number of QA pairs generated
            - error (str, optional): Error message if generation failed
    """
    # Retrieve the LLM configuration
    config = db.query(LLMConfig).filter(LLMConfig.id == llm_config_id).first()
    if not config:
        return {
            "success": False,
            "file_path": "",
            "sample_count": 0,
            "error": f"LLM config with id {llm_config_id} not found",
        }

    # Set up environment variables for DeepEval based on the provider
    import os
    _configure_llm_env(config)

    try:
        from deepeval.synthesizer import Synthesizer

        # Initialize the Synthesizer with the appropriate model
        synthesizer = _create_synthesizer(config)

        # Generate golden set from the source text
        # We split the source text into manageable chunks if it's very long
        chunks = _split_text(source_text, max_chars=3000)

        synthesizer.generate_goldens_from_docs(
            context=chunks,
            max_goldens_per_document=3,
        )

        # Extract the generated goldens
        goldens = synthesizer.goldens

        if not goldens:
            return {
                "success": False,
                "file_path": "",
                "sample_count": 0,
                "error": "Synthesizer generated no golden test cases.",
            }

        # Save the golden set to a file
        upload_dir = settings.upload_path
        upload_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        golden_filename = f"golden_{timestamp}.json"
        golden_path = upload_dir / golden_filename

        # Convert goldens to serializable format
        golden_records = []
        for golden in goldens:
            record = {
                "input": golden.input if hasattr(golden, "input") else "",
                "actual_output": golden.actual_output if hasattr(golden, "actual_output") else "",
                "expected_output": golden.expected_output if hasattr(golden, "expected_output") else "",
                "context": golden.context if hasattr(golden, "context") else [],
            }
            golden_records.append(record)

        with open(golden_path, "w", encoding="utf-8") as f:
            json.dump(golden_records, f, indent=2, ensure_ascii=False)

        return {
            "success": True,
            "file_path": str(golden_path),
            "sample_count": len(golden_records),
        }

    except ImportError as exc:
        return {
            "success": False,
            "file_path": "",
            "sample_count": 0,
            "error": f"DeepEval not properly installed: {str(exc)}",
        }
    except Exception as exc:
        return {
            "success": False,
            "file_path": "",
            "sample_count": 0,
            "error": f"Golden generation error: {str(exc)}",
        }


def _configure_llm_env(config: LLMConfig) -> None:
    """Set environment variables for the LLM provider."""
    import os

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

    # For ollama and other providers that use OPENAI_API_BASE convention
    if config.base_url and provider in ("ollama", "local"):
        os.environ["OPENAI_API_KEY"] = config.api_key or "ollama"
        os.environ["OPENAI_API_BASE"] = config.base_url


def _create_synthesizer(config: LLMConfig):
    """Create a DeepEval Synthesizer instance configured with the given LLM config."""
    from deepeval.synthesizer import Synthesizer

    provider = config.provider.lower()

    try:
        if provider == "openai":
            from deepeval.models import OpenAIModel
            model_name = config.model_name or "gpt-4o"
            llm = OpenAIModel(model=model_name, api_key=config.api_key, base_url=config.base_url)
            return Synthesizer(model=llm)

        elif provider == "anthropic":
            from deepeval.models import AnthropicModel
            model_name = config.model_name or "claude-3-opus-20240229"
            llm = AnthropicModel(model=model_name, api_key=config.api_key)
            return Synthesizer(model=llm)

        elif provider == "ollama":
            from deepeval.models import OllamaModel
            model_name = config.model_name or "llama3"
            base_url = config.base_url or "http://localhost:11434"
            llm = OllamaModel(model_name=model_name, base_url=base_url)
            return Synthesizer(model=llm)

        else:
            # Default: try OpenAI-compatible approach
            from deepeval.models import OpenAIModel
            llm = OpenAIModel(
                model=config.model_name,
                api_key=config.api_key or "not-needed",
                base_url=config.base_url,
            )
            return Synthesizer(model=llm)

    except Exception:
        # Fallback: use the default Synthesizer which relies on env vars
        return Synthesizer()


def _split_text(text: str, max_chars: int = 3000) -> list[str]:
    """
    Split text into chunks of approximately max_chars characters.

    Tries to split on paragraph boundaries to preserve context coherence.
    """
    if len(text) <= max_chars:
        return [text]

    chunks = []
    paragraphs = text.split("\n\n")
    current_chunk = ""

    for paragraph in paragraphs:
        if len(current_chunk) + len(paragraph) + 2 > max_chars:
            if current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = paragraph
            else:
                # Single paragraph exceeds max_chars, split it by sentences
                sentences = paragraph.replace(". ", ".\n").split("\n")
                for sentence in sentences:
                    if len(current_chunk) + len(sentence) + 1 > max_chars:
                        if current_chunk:
                            chunks.append(current_chunk.strip())
                        current_chunk = sentence
                    else:
                        current_chunk += " " + sentence if current_chunk else sentence
        else:
            current_chunk += "\n\n" + paragraph if current_chunk else paragraph

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks