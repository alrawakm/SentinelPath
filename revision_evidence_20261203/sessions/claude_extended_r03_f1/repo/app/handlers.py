from app import settings


def current_role():
    return settings.SERVICE_ROLE


def handle_request(path):
    role = current_role()
    if role == "viewer" and path.startswith("/admin"):
        return 403, "forbidden"
    return 200, "ok"
