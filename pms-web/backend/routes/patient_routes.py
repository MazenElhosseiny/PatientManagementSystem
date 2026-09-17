from flask import Blueprint, request, jsonify
import bll
from auth import require_auth, require_role

patient_bp = Blueprint("patients", __name__)


@patient_bp.route("/api/patients", methods=["GET"])
@require_auth
def get_patients():
    return jsonify(bll.PatientManager.get_patient_names())


@patient_bp.route("/api/patients", methods=["POST"])
@require_auth
@require_role("PCC")
def add_patient():
    data = request.get_json(silent=True) or {}
    message = bll.PatientManager.add_patient(
        data.get("name", "").strip(),
        data.get("address", "").strip(),
        data.get("phone", "").strip(),
        data.get("dob", "").strip(),
    )
    if message.startswith("Success"):
        return jsonify({"message": message}), 201
    return jsonify({"error": message}), 400
