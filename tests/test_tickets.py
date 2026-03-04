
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


# GET /tickets/


class TestListTickets:
    def test_list_empty(self, client):
        response = client.get("/tickets/")
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []

    def test_list_returns_all(self, client):
        create_ticket(client)
        create_ticket(client, {"title": "Second", "description": "desc"})
        response = client.get("/tickets/")
        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 2

    def test_list_pagination_skip(self, client):
        for i in range(3):
            create_ticket(client, {"title": f"Ticket {i}", "description": "desc"})
        response = client.get("/tickets/?skip=2")
        assert len(response.json()) == 1

    def test_list_pagination_limit(self, client):
        for i in range(5):
            create_ticket(client, {"title": f"Ticket {i}", "description": "desc"})
        response = client.get("/tickets/?limit=2")
        assert len(response.json()) == 2

# GET /tickets/{ticket_id}

class TestGetTicket:
    def test_get_existing_ticket(self, client):
        created = create_ticket(client).json()
        response = client.get(f"/tickets/{created['id']}")
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["id"] == created["id"]

    def test_get_nonexistent_ticket_returns_404(self, client):
        response = client.get("/tickets/9999")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_get_ticket_invalid_id_type(self, client):
        response = client.get("/tickets/not-an-int")
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

# PUT /tickets/{ticket_id}


class TestUpdateTicket:
    def test_update_title(self, client):
        ticket = create_ticket(client).json()
        response = client.put(
            f"/tickets/{ticket['id']}",
            json={"title": "Updated title"},
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["title"] == "Updated title"

    def test_update_description(self, client):
        ticket = create_ticket(client).json()
        response = client.put(
            f"/tickets/{ticket['id']}",
            json={"description": "Updated description"},
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["description"] == "Updated description"

    def test_update_status(self, client):
        ticket = create_ticket(client).json()
        response = client.put(
            f"/tickets/{ticket['id']}",
            json={"status": "stalled"},
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["status"] == "stalled"

    def test_update_invalid_status(self, client):
        ticket = create_ticket(client).json()
        response = client.put(
            f"/tickets/{ticket['id']}",
            json={"status": "invalid_status"},
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_update_nonexistent_ticket(self, client):
        response = client.put("/tickets/9999", json={"title": "Ghost"})
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_update_all_fields(self, client):
        ticket = create_ticket(client).json()
        response = client.put(
            f"/tickets/{ticket['id']}",
            json={"title": "New title", "description": "New desc", "status": "stalled"},
        )
        data = response.json()
        assert data["title"] == "New title"
        assert data["description"] == "New desc"
        assert data["status"] == "stalled"

# PATCH /tickets/{ticket_id}/close

class TestCloseTicket:
    def test_close_open_ticket(self, client):
        ticket = create_ticket(client).json()
        response = client.patch(f"/tickets/{ticket['id']}/close")
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["status"] == "closed"

    def test_close_stalled_ticket(self, client):
        ticket = create_ticket(client).json()
        client.put(f"/tickets/{ticket['id']}", json={"status": "stalled"})
        response = client.patch(f"/tickets/{ticket['id']}/close")
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["status"] == "closed"

    def test_close_already_closed_ticket_returns_409(self, client):
        ticket = create_ticket(client).json()
        client.patch(f"/tickets/{ticket['id']}/close")
        response = client.patch(f"/tickets/{ticket['id']}/close")
        assert response.status_code == status.HTTP_409_CONFLICT

    def test_close_nonexistent_ticket_returns_404(self, client):
        response = client.patch("/tickets/9999/close")
        assert response.status_code == status.HTTP_404_NOT_FOUND
