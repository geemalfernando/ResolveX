"""Every route must ask for a login unless it is on the public list."""

import pytest
from fastapi.testclient import TestClient

from backend.app.auth import AuthPrincipal, current_user
from backend.app.main import app

PUBLIC = {("GET", "/health"), ("GET", "/api/model/status"), ("GET", "/commerce/catalog"), ("POST", "/commerce/riders/join")}
client = TestClient(app)


def routes():
    for path, methods in app.openapi()["paths"].items():
        for method in methods:
            if (method.upper(), path) not in PUBLIC:
                yield method.upper(), path


@pytest.mark.parametrize("method,path", sorted(routes()))
def test_needs_a_login(method, path):
    url = path
    for name in ("order_id", "case_id", "customer_id", "zone_id"):
        url = url.replace("{%s}" % name, "00000000-0000-0000-0000-000000000000")
    assert client.request(method, url).status_code == 401


@pytest.mark.parametrize("role,status", [("customer", 403), ("rider", 403), ("partner", 403), ("ops", 422), ("admin", 422)])
def test_only_staff_can_run_the_aggregator(role, status):
    app.dependency_overrides[current_user] = lambda: AuthPrincipal(user_id="u", email=None, role=role)
    try:
        # 422 means the login was accepted and only the empty body was refused.
        assert client.post("/aggregator/run", json={}).status_code == status
    finally:
        app.dependency_overrides.clear()
