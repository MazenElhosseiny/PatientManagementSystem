from flask import Blueprint, request, jsonify, g
import bll
from auth import require_auth, require_role

appointment_bp = Blueprint("appointments", __name__)


@appointment_bp.route("/api/appointments", methods=["GET"])
@require_auth
def get_appointments():
    appointments = bll.AppointmentManager.get_appointments(g.user)
    return jsonify([a.to_dict() for a in appointments])


@appointment_bp.route("/api/appointments", methods=["POST"])
@require_auth
@require_role("PCC")
def add_appointment():
    data = request.get_json(silent=True) or {}
    message = bll.AppointmentManager.add_appointment(
        data.get("patient_name", "").strip(),
        data.get("clinician_name", "").strip(),
        data.get("date_time", "").strip(),
    )
    if message.startswith("Success"):
        return jsonify({"message": message}), 201
    return jsonify({"error": message}), 400


@appointment_bp.route("/api/appointments", methods=["DELETE"])
@require_auth
@require_role("PCC")
def delete_appointment():
    data = request.get_json(silent=True) or {}
    message = bll.AppointmentManager.delete_appointment(
        data.get("patient_name", "").strip(),
        data.get("date_time", "").strip(),
    )
    if message.startswith("Success"):
        return jsonify({"message": message})
    return jsonify({"error": message}), 400


@appointment_bp.route("/api/appointments/notes", methods=["PATCH"])
@require_auth
@require_role("Clinician")
def update_notes():
    data = request.get_json(silent=True) or {}
    message = bll.AppointmentManager.update_notes(
        g.user["id"],
        data.get("patient_name", "").strip(),
        data.get("date_time", "").strip(),
        data.get("notes", ""),
    )
    if message.startswith("Success"):
        return jsonify({"message": message})
    return jsonify({"error": message}), 400

@appointment_bp.route("/api/appointments/datetime", methods=["PATCH"])
@require_auth
@require_role("PCC")
def update_datetime():
    data = request.get_json(silent=True) or {}
    patient_name = data.get("patient_name", "").strip()
    old_date_time = data.get("old_date_time", "").strip()
    new_date_time = data.get("new_date_time", "").strip()
    print(f"[DEBUG] reschedule request: patient={patient_name!r} old={old_date_time!r} new={new_date_time!r}")
    message = bll.AppointmentManager.update_appointment_datetime(
        patient_name, old_date_time, new_date_time
    )
    if message.startswith("Success"):
        return jsonify({"message": message})
    return jsonify({"error": message}), 400