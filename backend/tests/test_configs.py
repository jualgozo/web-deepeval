"""Tests for the LLM Config API endpoints."""

import pytest


class TestListConfigs:
    """Tests for GET /api/configs."""

    def test_list_configs_empty(self, client):
        """Should return empty list when no configs exist."""
        response = client.get("/api/configs/")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_configs_returns_all(self, client, sample_config_data):
        """Should return all created configs."""
        client.post("/api/configs/", json=sample_config_data)
        response = client.get("/api/configs/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["provider"] == "openai"
        assert data[0]["model_name"] == "gpt-4o"

    def test_list_configs_ordered_by_created_at(self, client, sample_config_data, sample_ollama_config_data):
        """Should return configs ordered by creation date (most recent first)."""
        client.post("/api/configs/", json=sample_config_data)
        client.post("/api/configs/", json=sample_ollama_config_data)
        response = client.get("/api/configs/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        # Most recent first
        assert data[0]["provider"] == "ollama"


class TestCreateConfig:
    """Tests for POST /api/configs."""

    def test_create_config_success(self, client, sample_config_data):
        """Should create a new LLM config successfully."""
        response = client.post("/api/configs/", json=sample_config_data)
        assert response.status_code == 201
        data = response.json()
        assert data["id"] is not None
        assert data["provider"] == "openai"
        assert data["model_name"] == "gpt-4o"
        assert data["api_key"] == "sk-test-key-12345"
        assert data["is_default"] is False
        assert "created_at" in data

    def test_create_config_with_default(self, client, sample_default_config_data, sample_config_data):
        """Should unset existing default when creating a new default config."""
        # Create a default config
        response1 = client.post("/api/configs/", json=sample_default_config_data)
        assert response1.status_code == 201
        default_id = response1.json()["id"]

        # Create another default config
        new_default = {
            "provider": "anthropic",
            "model_name": "claude-3-opus-20240229",
            "api_key": "sk-ant-test",
            "is_default": True,
        }
        response2 = client.post("/api/configs/", json=new_default)
        assert response2.status_code == 201

        # The first config should no longer be default
        get_response = client.get(f"/api/configs/{default_id}")
        assert get_response.json()["is_default"] is False

    def test_create_ollama_config_null_api_key(self, client, sample_ollama_config_data):
        """Should allow creating an Ollama config with null API key."""
        response = client.post("/api/configs/", json=sample_ollama_config_data)
        assert response.status_code == 201
        data = response.json()
        assert data["provider"] == "ollama"
        assert data["api_key"] is None
        assert data["base_url"] == "http://localhost:11434"


class TestGetConfig:
    """Tests for GET /api/configs/{id}."""

    def test_get_config_by_id(self, client, sample_config_data):
        """Should return a specific config by its ID."""
        create_response = client.post("/api/configs/", json=sample_config_data)
        config_id = create_response.json()["id"]

        get_response = client.get(f"/api/configs/{config_id}")
        assert get_response.status_code == 200
        data = get_response.json()
        assert data["id"] == config_id
        assert data["provider"] == "openai"

    def test_get_config_not_found(self, client):
        """Should return 404 for a nonexistent config ID."""
        response = client.get("/api/configs/9999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestUpdateConfig:
    """Tests for PUT /api/configs/{id}."""

    def test_update_config_field(self, client, sample_config_data):
        """Should update specific fields of a config."""
        create_response = client.post("/api/configs/", json=sample_config_data)
        config_id = create_response.json()["id"]

        update_data = {"model_name": "gpt-4o-mini"}
        update_response = client.put(f"/api/configs/{config_id}", json=update_data)
        assert update_response.status_code == 200
        data = update_response.json()
        assert data["model_name"] == "gpt-4o-mini"
        # Other fields should remain unchanged
        assert data["provider"] == "openai"

    def test_update_config_set_default(self, client, sample_default_config_data, sample_config_data):
        """Should unset previous default when setting a new default."""
        response1 = client.post("/api/configs/", json=sample_default_config_data)
        default_id = response1.json()["id"]

        response2 = client.post("/api/configs/", json=sample_config_data)
        other_id = response2.json()["id"]

        # Set the other config as default
        update_response = client.put(f"/api/configs/{other_id}", json={"is_default": True})
        assert update_response.status_code == 200
        assert update_response.json()["is_default"] is True

        # The original default should no longer be default
        get_response = client.get(f"/api/configs/{default_id}")
        assert get_response.json()["is_default"] is False

    def test_update_config_not_found(self, client):
        """Should return 404 for updating a nonexistent config."""
        response = client.put("/api/configs/9999", json={"model_name": "test"})
        assert response.status_code == 404


class TestDeleteConfig:
    """Tests for DELETE /api/configs/{id}."""

    def test_delete_config_success(self, client, sample_config_data):
        """Should delete a config and return 204."""
        create_response = client.post("/api/configs/", json=sample_config_data)
        config_id = create_response.json()["id"]

        delete_response = client.delete(f"/api/configs/{config_id}")
        assert delete_response.status_code == 204

        # Verify it's gone
        get_response = client.get(f"/api/configs/{config_id}")
        assert get_response.status_code == 404

    def test_delete_config_not_found(self, client):
        """Should return 404 for deleting a nonexistent config."""
        response = client.delete("/api/configs/9999")
        assert response.status_code == 404