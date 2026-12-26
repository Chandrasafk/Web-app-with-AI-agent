from unittest.mock import patch
import pytest
import api


@pytest.fixture
def client():
    api.app.config["TESTING"] = True
    with api.app.test_client() as client:
        yield client


def test_chat_uses_mocked_ai(client):
    with patch("api.run_agent", return_value="mocked reply") as mock_ai:
        response = client.post("/chat", json={"message": "hello"})

    assert response.status_code == 200
    assert response.get_json() == {"reply": "mocked reply"}
    mock_ai.assert_called_once_with("hello")


def test_chat_rejects_empty_payload(client):
    response = client.post("/chat", json={})
    assert response.status_code in (400, 422)
