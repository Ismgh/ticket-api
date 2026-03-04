import pytest
from fastapi import status

#Helpers

VALID_PAYLOAD = {"title": "Login broken", "description": "500 error on submit."}

def create_ticket(client, payload=None):
    payload = payload or VALID_PAYLOAD
    return client.post("/tickets/", json=payload)

# Health check

class TestHealthCheck:
    def test_health_check(self, client):
        response = client.get("/")
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {"status": "ok", "message": "Ticket API is running."}


# POST /tickets/


class TestCreateTicket:
    def test_create_ticket_success(self, client):
        response = create_ticket(client)
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["title"] == VALID_PAYLOAD["title"]
        assert data["description"] == VALID_PAYLOAD["description"]
        assert data["status"] == "open"
        assert "id" in data
        assert "created_at" in data

    def test_create_ticket_missing_title(self, client):
        response = client.post("/tickets/", json={"description": "No title here."})
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_create_ticket_missing_description(self, client):
        response = client.post("/tickets/", json={"title": "No description."})
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_create_ticket_empty_title(self, client):
        response = client.post("/tickets/", json={"title": "", "description": "desc"})
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_create_ticket_empty_description(self, client):
        response = client.post("/tickets/", json={"title": "title", "description": ""})
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_create_multiple_tickets_increments_id(self, client):
        first = create_ticket(client).json()
        second = create_ticket(client, {"title": "Second", "description": "desc"}).json()
        assert second["id"] == first["id"] + 1