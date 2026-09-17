from flask import Blueprint, jsonify
import bll
from auth import require_auth

clinician_bp = Blueprint("clinicians", __name__)


@clinician_bp.route("/api/clinicians", methods=["GET"])
@require_auth
def get_clinicians():
    return jsonify(bll.ClinicianManager.get_clinician_names())
