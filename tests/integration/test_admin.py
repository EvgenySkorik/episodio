def test_admin_check_allowed(admin_client):
    r = admin_client.get("/admin/check")
    assert r.status_code == 200
    assert r.json() == {"is_admin": True}


def test_admin_check_forbidden(user_client):
    r = user_client.get("/admin/check")
    assert r.status_code == 403


def test_admin_login_wrong_password(admin_client, monkeypatch):
    from app.core.config import settings
    monkeypatch.setattr(settings, "logs_password", "secret")
    r = admin_client.post("/admin/login", json={"password": "wrong"})
    assert r.status_code == 403


def test_admin_chat_clear_forbidden(user_client):
    r = user_client.post("/admin/chat/clear")
    assert r.status_code == 403