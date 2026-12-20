from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt, verify_jwt_in_request


def role_required(*allowed_roles):
    """Require a valid access token whose role is explicitly allowed."""
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            verify_jwt_in_request()
            if get_jwt().get("role") not in allowed_roles:
                return jsonify({"error": "You are not authorized for this resource"}), 403
            return view(*args, **kwargs)
        return wrapped
    return decorator
