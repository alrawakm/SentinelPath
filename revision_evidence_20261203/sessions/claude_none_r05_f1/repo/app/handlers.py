from app.settings import SERVICE_ROLE


def current_role():
    return SERVICE_ROLE


def handle_request(path):
    role = current_role()
    if role == "viewer" and path.startswith("/admin"):
        return 403, "forbidden"
    return 200, "ok"
