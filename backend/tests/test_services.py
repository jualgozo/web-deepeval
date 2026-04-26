"""Tests for the eval engine service (unit tests for pure functions)."""

import json
import os
import tempfile
import pytest

from backend.app.services.eval_engine import (
    _load_dataset,
    _load_json,
    _load_jsonl,
    _load_csv,
    _compute_overall_score,
)
from backend.app.services.golden_gen import _split_text


class TestLoadDataset:
    """Tests for dataset loading functions."""

    def test_load_json_dataset(self):
        """Should load test cases from a JSON file."""
        data = [
            {"input": "What is AI?", "actual_output": "AI is artificial intelligence.", "expected_output": "Artificial intelligence", "context": ["AI is a branch of CS."]},
        ]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(data, f)
            f.flush()
            try:
                result = _load_dataset(f.name)
                assert len(result) == 1
                assert result[0]["input"] == "What is AI?"
                assert result[0]["actual_output"] == "AI is artificial intelligence."
            finally:
                os.unlink(f.name)

    def test_load_json_dataset_with_items_key(self):
        """Should load test cases from a JSON dict with 'test_cases' key."""
        data = {"test_cases": [
            {"input": "q1", "actual_output": "a1"},
        ]}
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(data, f)
            f.flush()
            try:
                result = _load_dataset(f.name)
                assert len(result) == 1
            finally:
                os.unlink(f.name)

    def test_load_jsonl_dataset(self):
        """Should load test cases from a JSONL file."""
        lines = [
            '{"input": "q1", "actual_output": "a1"}',
            '{"input": "q2", "actual_output": "a2"}',
        ]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False, encoding="utf-8") as f:
            f.write("\n".join(lines))
            f.flush()
            try:
                result = _load_dataset(f.name)
                assert len(result) == 2
                assert result[0]["input"] == "q1"
                assert result[1]["input"] == "q2"
            finally:
                os.unlink(f.name)

    def test_load_csv_dataset(self):
        """Should load test cases from a CSV file."""
        import csv
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["input", "actual_output", "expected_output"])
            writer.writerow(["What is AI?", "AI is...", "Artificial intelligence"])
            writer.writerow(["What is ML?", "ML is...", "Machine learning"])
            f.flush()
            try:
                result = _load_dataset(f.name)
                assert len(result) == 2
                assert result[0]["input"] == "What is AI?"
            finally:
                os.unlink(f.name)

    def test_load_dataset_unsupported_format(self):
        """Should raise ValueError for unsupported formats."""
        with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as f:
            f.write(b"content")
            f.flush()
            try:
                with pytest.raises(ValueError, match="Unsupported dataset format"):
                    _load_dataset(f.name)
            finally:
                os.unlink(f.name)

    def test_load_dataset_file_not_found(self):
        """Should raise FileNotFoundError for missing files."""
        with pytest.raises(FileNotFoundError, match="not found"):
            _load_dataset("/nonexistent/path/data.json")


class TestLoadJson:
    """Tests for the _load_json helper."""

    def test_load_json_list(self):
        """Should parse a JSON list of test cases."""
        data = [
            {"input": "q1", "actual_output": "a1", "context": "some context"},
        ]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(data, f)
            f.flush()
            try:
                result = _load_json(f.name)
                assert len(result) == 1
                # Context should be converted to a list
                assert result[0]["context"] == ["some context"]
            finally:
                os.unlink(f.name)

    def test_load_json_with_items_key(self):
        """Should extract items from 'items' key in a dict."""
        data = {"items": [{"input": "q1", "actual_output": "a1"}]}
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(data, f)
            f.flush()
            try:
                result = _load_json(f.name)
                assert len(result) == 1
            finally:
                os.unlink(f.name)


class TestLoadCsv:
    """Tests for the _load_csv helper."""

    def test_load_csv_with_alternate_column_names(self):
        """Should handle alternate column names like 'question' and 'answer'."""
        import csv
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["question", "answer", "reference"])
            writer.writerow(["What is AI?", "AI is...", "Artificial intelligence"])
            f.flush()
            try:
                result = _load_csv(f.name)
                assert len(result) == 1
                assert result[0]["input"] == "What is AI?"
                assert result[0]["actual_output"] == "AI is..."
                assert result[0]["expected_output"] == "Artificial intelligence"
            finally:
                os.unlink(f.name)

    def test_load_csv_with_context_pipe_delimited(self):
        """Should split pipe-delimited context into a list."""
        import csv
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["input", "actual_output", "context"])
            writer.writerow(["q1", "a1", "ctx1|ctx2|ctx3"])
            f.flush()
            try:
                result = _load_csv(f.name)
                assert result[0]["context"] == ["ctx1", "ctx2", "ctx3"]
            finally:
                os.unlink(f.name)


class TestComputeOverallScore:
    """Tests for the _compute_overall_score function."""

    def test_compute_overall_score_empty(self):
        """Should return 0.0 for empty results."""
        assert _compute_overall_score([]) == 0.0

    def test_compute_overall_score_single_test_case(self):
        """Should compute average of metric scores."""
        results = [
            {
                "metric_scores": [
                    {"metric": "faithfulness", "score": 0.8, "reason": "", "success": True},
                    {"metric": "answer_relevancy", "score": 0.6, "reason": "", "success": True},
                ]
            }
        ]
        score = _compute_overall_score(results)
        assert score == 0.7

    def test_compute_overall_score_multiple_test_cases(self):
        """Should compute average across all test cases and metrics."""
        results = [
            {"metric_scores": [{"metric": "m1", "score": 1.0}]},
            {"metric_scores": [{"metric": "m1", "score": 0.5}]},
        ]
        score = _compute_overall_score(results)
        assert score == 0.75

    def test_compute_overall_score_handles_none_scores(self):
        """Should handle None scores by treating them as 0.0."""
        results = [
            {"metric_scores": [{"metric": "m1", "score": None}]}
        ]
        score = _compute_overall_score(results)
        assert score == 0.0

    def test_compute_overall_score_rounds_to_4_decimals(self):
        """Should round the overall score to 4 decimal places."""
        results = [
            {"metric_scores": [
                {"metric": "m1", "score": 0.33333},
                {"metric": "m2", "score": 0.66666},
            ]}
        ]
        score = _compute_overall_score(results)
        assert score == round((0.33333 + 0.66666) / 2, 4)


class TestSplitText:
    """Tests for the _split_text helper."""

    def test_split_text_short_text(self):
        """Should not split text that's under the max length."""
        text = "Short text"
        result = _split_text(text, max_chars=100)
        assert len(result) == 1
        assert result[0] == "Short text"

    def test_split_text_long_text(self):
        """Should split long text into chunks."""
        # Create text that exceeds 100 characters to test splitting
        paragraph = "This is a sentence with enough content to be meaningful. " * 5  # ~280 chars
        text = paragraph + "\n\n" + paragraph + "\n\n" + paragraph  # total > 800 chars
        result = _split_text(text, max_chars=300)
        assert len(result) > 1

    def test_split_text_preserves_paragraphs(self):
        """Should try to split on paragraph boundaries."""
        text = "First paragraph with some content.\n\nSecond paragraph with more content."
        result = _split_text(text, max_chars=10000)
        # Short enough to fit in one chunk
        assert len(result) == 1
        assert "First paragraph" in result[0]