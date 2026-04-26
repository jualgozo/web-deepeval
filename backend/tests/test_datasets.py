"""Tests for the Dataset API endpoints."""

import io
import json
import pytest
from pathlib import Path


class TestListDatasets:
    """Tests for GET /api/datasets."""

    def test_list_datasets_empty(self, client):
        """Should return empty list when no datasets exist."""
        response = client.get("/api/datasets/")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_datasets_returns_all(self, client):
        """Should return all uploaded datasets."""
        # Upload two files
        csv_content = "input,actual_output\nhello,hi there\nwhat is AI,artificial intelligence"
        client.post(
            "/api/datasets/upload",
            files={"file": ("test.csv", io.BytesIO(csv_content.encode()), "text/csv")},
        )
        json_content = json.dumps([{"input": "test", "actual_output": "response"}])
        client.post(
            "/api/datasets/upload",
            files={"file": ("test.json", io.BytesIO(json_content.encode()), "application/json")},
        )
        response = client.get("/api/datasets/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2


class TestUploadDataset:
    """Tests for POST /api/datasets/upload."""

    def test_upload_csv_file(self, client):
        """Should upload a CSV file and create a dataset record."""
        csv_content = "input,actual_output\nhello,hi there\nwhat is AI,artificial intelligence"
        response = client.post(
            "/api/datasets/upload",
            files={"file": ("test_dataset.csv", io.BytesIO(csv_content.encode()), "text/csv")},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["id"] is not None
        assert data["name"] == "test_dataset.csv"
        assert data["type"] == "upload"
        assert data["file_path"] is not None

    def test_upload_json_file(self, client):
        """Should upload a JSON file and create a dataset record."""
        json_content = json.dumps([
            {"input": "What is AI?", "actual_output": "AI is..."},
        ])
        response = client.post(
            "/api/datasets/upload",
            files={"file": ("dataset.json", io.BytesIO(json_content.encode()), "application/json")},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "dataset.json"
        assert data["type"] == "upload"

    def test_upload_jsonl_file(self, client):
        """Should upload a JSONL file and create a dataset record."""
        jsonl_content = '{"input": "q1", "actual_output": "a1"}\n{"input": "q2", "actual_output": "a2"}'
        response = client.post(
            "/api/datasets/upload",
            files={"file": ("data.jsonl", io.BytesIO(jsonl_content.encode()), "application/json")},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "data.jsonl"

    def test_upload_unsupported_file_type(self, client):
        """Should reject unsupported file types."""
        response = client.post(
            "/api/datasets/upload",
            files={"file": ("document.pdf", io.BytesIO(b"fake pdf content"), "application/pdf")},
        )
        assert response.status_code == 400
        assert "Unsupported file type" in response.json()["detail"]

    def test_upload_with_name_and_description(self, client):
        """Should use provided name and description when uploading."""
        csv_content = "input,actual_output\nhello,hi"
        response = client.post(
            "/api/datasets/upload",
            files={"file": ("mydata.csv", io.BytesIO(csv_content.encode()), "text/csv")},
            data={"name": "My Custom Dataset", "description": "A test dataset"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "My Custom Dataset"
        assert data["description"] == "A test dataset"


class TestGetDataset:
    """Tests for GET /api/datasets/{id}."""

    def test_get_dataset_by_id(self, client):
        """Should return a specific dataset by its ID."""
        csv_content = "input,actual_output\nhello,hi"
        create_response = client.post(
            "/api/datasets/upload",
            files={"file": ("get_test.csv", io.BytesIO(csv_content.encode()), "text/csv")},
        )
        dataset_id = create_response.json()["id"]

        get_response = client.get(f"/api/datasets/{dataset_id}")
        assert get_response.status_code == 200
        data = get_response.json()
        assert data["id"] == dataset_id
        assert "get_test.csv" in data["name"]

    def test_get_dataset_not_found(self, client):
        """Should return 404 for a nonexistent dataset ID."""
        response = client.get("/api/datasets/9999")
        assert response.status_code == 404


class TestDeleteDataset:
    """Tests for DELETE /api/datasets/{id}."""

    def test_delete_dataset_success(self, client):
        """Should delete a dataset and its file."""
        csv_content = "input,actual_output\nhello,hi"
        create_response = client.post(
            "/api/datasets/upload",
            files={"file": ("delete_test.csv", io.BytesIO(csv_content.encode()), "text/csv")},
        )
        dataset_id = create_response.json()["id"]
        file_path = create_response.json()["file_path"]

        delete_response = client.delete(f"/api/datasets/{dataset_id}")
        assert delete_response.status_code == 204

        # Verify it's gone from the API
        get_response = client.get(f"/api/datasets/{dataset_id}")
        assert get_response.status_code == 404

    def test_delete_dataset_not_found(self, client):
        """Should return 404 for deleting a nonexistent dataset."""
        response = client.delete("/api/datasets/9999")
        assert response.status_code == 404