from app.settings import service_role


def current_role():
    return service_role


def handle_request(path):
    role = current_role()
    if role == "viewer" and path.startswith("/admin"):
        return 403, "forbidden"
    return 200, "ok"
