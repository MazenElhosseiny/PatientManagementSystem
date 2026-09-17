from flask import Blueprint, request, jsonify
import bll
from auth import generate_token

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")

    if not username or not password:
        return jsonify({"error": "Username and password are required."}), 400

    success, result = bll.AuthManager.login(username, password)
    if not success:
        return jsonify({"error": result}), 401

    token = generate_token(result["id"], result["role"], result["clinician_id"])
    return jsonify({
        "token": token,
        "role": result["role"],
        "clinician_id": result["clinician_id"],
    })
