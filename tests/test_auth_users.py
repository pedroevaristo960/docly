import pytest

NEW = {"name": "Novo", "email": "novo@example.com", "password": "password123"}


def test_login_me_and_change_password(http, member):
    creds = {"email": "member1@example.com", "password": "password123"}
    assert http.post("/api/auth/login", json=creds).json()["token_type"] == "bearer"
    form = {"username": creds["email"], "password": creds["password"]}
    assert http.post("/api/auth/token", data=form).status_code == 200
    me = member.get("/api/auth/me").json()["data"]
    assert me["email"] == creds["email"] and "password" not in me

    change = {"current_password": "errada", "new_password": "nova-password"}
    assert member.post("/api/auth/change-password", json=change).status_code == 400
    change["current_password"] = "password123"
    assert member.post("/api/auth/change-password", json=change).status_code == 200
    assert http.post("/api/auth/login", json=creds).status_code == 401


def test_error_format(http):
    r = http.post("/api/auth/login", json={"email": "x@example.com", "password": "segredo-x"})
    assert r.status_code == 401
    assert r.json()["success"] is False and r.json()["error_code"] == "UNAUTHORIZED"
    assert r.json()["message"] == r.json()["detail"] == "Email ou senha incorretos"
    r = http.post("/api/auth/login", json={"password": "segredo-x"})
    assert r.status_code == 422 and "email" in r.json()["errors"] and "segredo-x" not in r.text
    assert http.get("/nada").json()["error_code"] == "NOT_FOUND"
    assert http.get("/api/users", headers={"Authorization": "Bearer lixo"}).status_code == 401


def test_register_requires_admin(http, member):
    assert http.post("/api/users/register", json=NEW).status_code == 401
    assert member.post("/api/users/register", json=NEW).status_code == 403


def test_admin_creates_only_in_own_company(admin):
    r = admin.post("/api/users/register", json={**NEW, "company_id": 2})
    assert r.status_code == 201 and r.json()["data"]["company_id"] == 1
    assert admin.post("/api/users/register", json=NEW).status_code == 409
    boss = {**NEW, "email": "b@example.com", "role": "superadmin"}
    assert admin.post("/api/users/register", json=boss).status_code == 403


@pytest.mark.parametrize("change", [{"role": "superadmin"}, {"role": "admin"}, {"company_id": 2}])
def test_member_cannot_escalate(member, change):
    assert member.put("/api/users/3", json=change).status_code == 403


def test_update_user(member, admin, other):
    # reenviar o objeto inteiro sem alterar o papel é permitido
    r = member.put("/api/users/3", json={"name": "Maria", "role": "member", "company_id": 1})
    assert r.status_code == 200 and r.json()["data"]["name"] == "Maria"
    assert member.put("/api/users/3", json={"name": None}).status_code == 400
    assert other.put("/api/users/3", json={"password": "hackeado123"}).status_code == 403
    assert admin.put("/api/users/3", json={"role": "admin"}).status_code == 200


def test_admin_cannot_manage_superadmin(root, admin):
    assert root.patch("/api/users/1/assign-company/1").status_code == 200
    assert admin.put("/api/users/1", json={"password": "hackeado123"}).status_code == 403
    assert admin.delete("/api/users/1").status_code == 403


def test_delete_and_list_users(admin, other, root):
    assert admin.delete("/api/users/2").status_code == 400
    assert other.delete("/api/users/3").status_code == 403
    assert {u["id"] for u in admin.get("/api/users").json()["data"]} == {2, 3}
    assert admin.delete("/api/users/3").json()["deleted_id"] == 3
    body = root.get("/api/users?limit=2").json()
    assert len(body["data"]) == 2 and body["pagination"] == {"page": 1, "limit": 2, "total": 4, "pages": 2}
    assert root.patch("/api/users/5/assign-company/99").status_code == 404
