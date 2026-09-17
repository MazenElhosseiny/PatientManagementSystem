from flask import Blueprint, jsonify
import bll
from auth import require_auth, require_role

report_bp = Blueprint("reports", __name__)


@report_bp.route("/api/reports/charges", methods=["GET"])
@require_auth
@require_role("PCC")
def charges_report():
    summary = bll.ReportManager.get_charges_summary()
    return jsonify([s.to_dict() for s in summary])
