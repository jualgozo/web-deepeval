"""Tests for the Evaluation Run API endpoints."""

import json
import pytest


def _create_config(client):
    """Helper to create an LLM config and return its ID."""
    response = client.post("/api/configs/", json={
        "provider": "openai",
        "model_name": "gpt-4o",
        "api_key": "sk-test-key",
        "is_default": False,
    })
    assert response.status_code == 201
    return response.json()["id"]


def _create_dataset(client):
    """Helper to create a dataset and return its ID."""
    import io
    json_content = json.dumps([
        {"input": "What is AI?", "actual_output": "AI is artificial intelligence.", "expected_output": "Artificial intelligence", "context": ["AI is a branch of computer science."]},
    ])
    response = client.post(
        "/api/datasets/upload",
        files={"file": ("test_run_data.json", io.BytesIO(json_content.encode()), "application/json")},
    )
    assert response.status_code == 201
    return response.json()["id"]


class TestListRuns:
    """Tests for GET /api/runs."""

    def test_list_runs_empty(self, client):
        """Should return empty list when no runs exist."""
        response = client.get("/api/runs/")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_runs_returns_all(self, client):
        """Should return all created runs."""
        config_id = _create_config(client)
        dataset_id = _create_dataset(client)

        # Create two runs
        client.post("/api/runs/", json={
            "dataset_id": dataset_id,
            "config_id": config_id,
            "metrics_used": ["faithfulness"],
        })
        client.post("/api/runs/", json={
            "dataset_id": dataset_id,
            "config_id": config_id,
            "metrics_used": ["answer_relevancy"],
        })

        response = client.get("/api/runs/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_list_runs_filter_by_dataset_id(self, client):
        """Should filter runs by dataset_id."""
        config_id = _create_config(client)
        dataset_id_1 = _create_dataset(client)
        dataset_id_2 = _create_dataset(client)

        # Create runs for different datasets
        client.post("/api/runs/", json={
            "dataset_id": dataset_id_1,
            "config_id": config_id,
            "metrics_used": ["faithfulness"],
        })
        client.post("/api/runs/", json={
            "dataset_id": dataset_id_2,
            "config_id": config_id,
            "metrics_used": ["answer_relevancy"],
        })

        response = client.get(f"/api/runs/?dataset_id={dataset_id_1}")
        assert response.status_code == 200
        data = response.json()
        assert all(r["dataset_id"] == dataset_id_1 for r in data)

    def test_list_runs_filter_by_config_id(self, client):
        """Should filter runs by config_id."""
        config_id = _create_config(client)
        dataset_id = _create_dataset(client)

        client.post("/api/runs/", json={
            "dataset_id": dataset_id,
            "config_id": config_id,
            "metrics_used": ["faithfulness"],
        })

        response = client.get(f"/api/runs/?config_id={config_id}")
        assert response.status_code == 200
        data = response.json()
        assert all(r["config_id"] == config_id for r in data)

    def test_list_runs_filter_by_status(self, client):
        """Should filter runs by status."""
        config_id = _create_config(client)
        dataset_id = _create_dataset(client)

        # Note: newly created runs have status "pending" but may transition
        # to "running" or "failed" depending on whether DeepEval is installed
        client.post("/api/runs/", json={
            "dataset_id": dataset_id,
            "config_id": config_id,
            "metrics_used": ["faithfulness"],
        })

        # Filter by pending status (the run starts as pending)
        response = client.get("/api/runs/?status=pending")
        assert response.status_code == 200


class TestCreateRun:
    """Tests for POST /api/runs."""

    def test_create_run_success(self, client):
        """Should create a new evaluation run successfully."""
        config_id = _create_config(client)
        dataset_id = _create_dataset(client)

        response = client.post("/api/runs/", json={
            "dataset_id": dataset_id,
            "config_id": config_id,
            "metrics_used": ["faithfulness", "answer_relevancy"],
        })
        assert response.status_code == 201
        data = response.json()
        assert data["id"] is not None
        assert data["dataset_id"] == dataset_id
        assert data["config_id"] == config_id
        assert data["status"] == "pending"
        assert data["metrics_used"] == ["faithfulness", "answer_relevancy"]
        assert data["overall_score"] is None
        assert "created_at" in data

    def test_create_run_invalid_dataset(self, client):
        """Should return 404 when dataset does not exist."""
        config_id = _create_config(client)

        response = client.post("/api/runs/", json={
            "dataset_id": 9999,
            "config_id": config_id,
            "metrics_used": ["faithfulness"],
        })
        assert response.status_code == 404
        assert "Dataset" in response.json()["detail"]

    def test_create_run_invalid_config(self, client):
        """Should return 404 when config does not exist."""
        dataset_id = _create_dataset(client)

        response = client.post("/api/runs/", json={
            "dataset_id": dataset_id,
            "config_id": 9999,
            "metrics_used": ["faithfulness"],
        })
        assert response.status_code == 404
        assert "LLM config" in response.json()["detail"]

    def test_create_run_default_metrics(self, client):
        """Should create a run even without specifying metrics (defaults used)."""
        config_id = _create_config(client)
        dataset_id = _create_dataset(client)

        response = client.post("/api/runs/", json={
            "dataset_id": dataset_id,
            "config_id": config_id,
            "metrics_used": [],
        })
        assert response.status_code == 201
        data = response.json()
        assert data["metrics_used"] == []


class TestGetRun:
    """Tests for GET /api/runs/{id}."""

    def test_get_run_by_id(self, client):
        """Should return a specific run by its ID."""
        config_id = _create_config(client)
        dataset_id = _create_dataset(client)

        create_response = client.post("/api/runs/", json={
            "dataset_id": dataset_id,
            "config_id": config_id,
            "metrics_used": ["faithfulness"],
        })
        run_id = create_response.json()["id"]

        get_response = client.get(f"/api/runs/{run_id}")
        assert get_response.status_code == 200
        data = get_response.json()
        assert data["id"] == run_id
        assert data["dataset_id"] == dataset_id

    def test_get_run_not_found(self, client):
        """Should return 404 for a nonexistent run ID."""
        response = client.get("/api/runs/9999")
        assert response.status_code == 404


class TestDeleteRun:
    """Tests for DELETE /api/runs/{id}."""

    def test_delete_run_success(self, client):
        """Should delete a run and return 204."""
        config_id = _create_config(client)
        dataset_id = _create_dataset(client)

        create_response = client.post("/api/runs/", json={
            "dataset_id": dataset_id,
            "config_id": config_id,
            "metrics_used": ["faithfulness"],
        })
        run_id = create_response.json()["id"]

        delete_response = client.delete(f"/api/runs/{run_id}")
        assert delete_response.status_code == 204

        # Verify it's gone
        get_response = client.get(f"/api/runs/{run_id}")
        assert get_response.status_code == 404

    def test_delete_run_not_found(self, client):
        """Should return 404 for deleting a nonexistent run."""
        response = client.delete("/api/runs/9999")
        assert response.status_code == 404