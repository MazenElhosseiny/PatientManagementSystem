import jwt
import datetime
from functools import wraps
from flask import request, jsonify, g
from config import Config


def generate_token(user_id, role, clinician_id):
    payload = {
        "id": user_id,
        "role": role,
        "clinician_id": clinician_id,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=Config.JWT_EXPIRY_HOURS),
        "iat": datetime.datetime.utcnow(),
    }
    return jwt.encode(payload, Config.JWT_SECRET, algorithm=Config.JWT_ALGORITHM)


def decode_token(token):
    return jwt.decode(token, Config.JWT_SECRET, algorithms=[Config.JWT_ALGORITHM])


def require_auth(f):
    """Validates the JWT and attaches the decoded user to flask.g.user.
    Every protected route needs this — it's the server-side replacement
    for the old GUI just hiding/disabling buttons."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or malformed Authorization header"}), 401

        token = auth_header.split(" ", 1)[1]
        try:
            g.user = decode_token(token)
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expired, please log in again"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401

        return f(*args, **kwargs)
    return wrapper


def require_role(*allowed_roles):
    """Stacks on top of require_auth. e.g. @require_role('PCC')
    This is the real enforcement the old Tkinter app was missing —
    previously only the buttons were hidden, nothing stopped a direct call."""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if g.user.get("role") not in allowed_roles:
                return jsonify({"error": "Access denied for your role"}), 403
            return f(*args, **kwargs)
        return wrapper
    return decorator
