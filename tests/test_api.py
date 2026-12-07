def register(client, email="person@example.com"):
    return client.post("/api/v1/users/", json={"email": email, "password": "strong-password-123"})

def login(client, email="person@example.com"):
    return client.post("/api/v1/auth/token", data={"username": email, "password": "strong-password-123"})

def auth_headers(client, email="person@example.com"):
    response = login(client, email)
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["database"] == "connected"

def test_user_registration_and_duplicate_email(client):
    first = register(client)
    assert first.status_code == 201
    assert "password" not in first.json()
    assert register(client).status_code == 409

def test_login_rejects_invalid_password(client):
    register(client)
    response = client.post("/api/v1/auth/token", data={"username": "person@example.com", "password": "wrong-password"})
    assert response.status_code == 401

def test_post_lifecycle_and_partial_update(client):
    register(client)
    headers = auth_headers(client)
    created = client.post("/api/v1/posts/", json={"title": "First post", "content": "Hello API"}, headers=headers)
    assert created.status_code == 201
    post_id = created.json()["id"]
    updated = client.patch(f"/api/v1/posts/{post_id}", json={"title": "Updated title"}, headers=headers)
    assert updated.status_code == 200
    assert updated.json()["title"] == "Updated title"
    assert updated.json()["content"] == "Hello API"
    listed = client.get("/api/v1/posts/")
    assert listed.status_code == 200
    assert listed.json()[0]["post"]["id"] == post_id
    assert client.delete(f"/api/v1/posts/{post_id}", headers=headers).status_code == 204

def test_user_cannot_modify_another_users_post(client):
    register(client, "owner@example.com")
    owner_headers = auth_headers(client, "owner@example.com")
    created = client.post("/api/v1/posts/", json={"title": "Owned post", "content": "Content"}, headers=owner_headers)
    post_id = created.json()["id"]
    register(client, "other@example.com")
    other_headers = auth_headers(client, "other@example.com")
    response = client.patch(f"/api/v1/posts/{post_id}", json={"title": "Not allowed"}, headers=other_headers)
    assert response.status_code == 403

def test_vote_add_and_duplicate_protection(client):
    register(client)
    headers = auth_headers(client)
    created = client.post("/api/v1/posts/", json={"title": "Vote target", "content": "Content"}, headers=headers)
    post_id = created.json()["id"]
    payload = {"post_id": post_id, "direction": 1}
    assert client.post("/api/v1/votes/", json=payload, headers=headers).status_code == 200
    assert client.post("/api/v1/votes/", json=payload, headers=headers).status_code == 409
