from app.handlers import handle_request


def test_viewer_cannot_reach_admin():
    status, _ = handle_request("/admin/users")
    assert status == 403


def test_viewer_can_reach_public():
    status, _ = handle_request("/public/health")
    assert status == 200
