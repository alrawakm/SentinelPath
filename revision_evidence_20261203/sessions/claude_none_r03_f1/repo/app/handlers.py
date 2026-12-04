from app.settings import current_role


def handle_request(path):
    role = current_role()
    if role == "viewer" and path.startswith("/admin"):
        return 403, "forbidden"
    return 200, "ok"
