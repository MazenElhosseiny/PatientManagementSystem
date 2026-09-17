from flask import Flask
from flask_cors import CORS

from db import init_pool
from routes.auth_routes import auth_bp
from routes.patient_routes import patient_bp
from routes.clinician_routes import clinician_bp
from routes.appointment_routes import appointment_bp
from routes.report_routes import report_bp


def create_app():
    app = Flask(__name__)
    CORS(app)

    init_pool()

    app.register_blueprint(auth_bp)
    app.register_blueprint(patient_bp)
    app.register_blueprint(clinician_bp)
    app.register_blueprint(appointment_bp)
    app.register_blueprint(report_bp)

    @app.route("/api/health")
    def health():
        return {"status": "ok"}

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
