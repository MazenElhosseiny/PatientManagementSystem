from db import get_connection
import mysql.connector


class PatientObject:
    def __init__(self, name, address, phone, dob, patient_id=None, pending_charges=0.00):
        self.patient_id = patient_id
        self.name = name
        self.address = address
        self.phone = phone
        self.dob = dob
        self.pending_charges = float(pending_charges)

    def to_dict(self):
        return {
            "id": self.patient_id,
            "name": self.name,
            "address": self.address,
            "phone": self.phone,
            "dob": str(self.dob) if self.dob else None,
            "pending_charges": self.pending_charges,
        }


class AppointmentObject:
    def __init__(self, appt_time, patient_name, clinician_name, confirmed, notes):
        self.appt_time = appt_time
        self.patient_name = patient_name
        self.clinician_name = clinician_name
        self.confirmed = bool(confirmed)
        self.notes = notes

    def to_dict(self):
        return {
            "appt_time": str(self.appt_time),
            "patient_name": self.patient_name,
            "clinician_name": self.clinician_name,
            "confirmed": self.confirmed,
            "notes": self.notes,
        }


class ChargeSummaryObject:
    def __init__(self, patient_name, balance):
        self.patient_name = patient_name
        self.total_charges = float(balance)

    def to_dict(self):
        return {"patient_name": self.patient_name, "total_charges": self.total_charges}


def get_user_for_login(username):
    """Fetches the user's stored hash + role so the caller can verify the
    password in Python with bcrypt. The DB no longer compares plaintext
    passwords itself (see migrations/001_add_password_hash.sql)."""
    db = get_connection()
    cursor = db.cursor(buffered=True)
    cursor.callproc("sp_GetUserForLogin", (username,))
    row = None
    for result in cursor.stored_results():
        row = result.fetchone()
    cursor.close()
    db.close()
    if not row:
        return None
    return {"id": row[0], "role": row[1], "clinician_id": row[2], "password_hash": row[3]}


class PatientDal:
    @staticmethod
    def get_patient_names():
        patients = []
        db = get_connection()
        cursor = db.cursor()
        cursor.callproc("getPatientNames")
        for result in cursor.stored_results():
            for item in result.fetchall():
                patients.append(item[0])
        cursor.close()
        db.close()
        return patients

    @staticmethod
    def add_patient(name, address, phone, dob):
        db = get_connection()
        cursor = db.cursor()
        try:
            cursor.callproc("addPatient", (name, address, phone, dob))
        except mysql.connector.Error as e:
            cursor.close()
            db.close()
            raise ValueError(f"Invalid patient data: {e}")
        db.commit()
        result_code = None
        for result in cursor.stored_results():
            row = result.fetchone()
            if row:
                result_code = row[0]
        cursor.close()
        db.close()
        return result_code


class ClinicianDal:
    @staticmethod
    def get_clinician_names():
        clinicians = []
        db = get_connection()
        cursor = db.cursor()
        cursor.callproc("getClinicianNames")
        for result in cursor.stored_results():
            for item in result.fetchall():
                clinicians.append(item[0])
        cursor.close()
        db.close()
        return clinicians


class AppointmentDal:
    @staticmethod
    def get_appointment_list(clinician_id):
        appointments = []
        db = get_connection()
        cursor = db.cursor()
        cursor.callproc("getAppointmentList", (clinician_id,))
        for result in cursor.stored_results():
            for item in result.fetchall():
                appointments.append(AppointmentObject(item[0], item[1], item[2], item[3], item[4]))
        cursor.close()
        db.close()
        return appointments

    @staticmethod
    def add_appointment(patient_name, clinician_name, date_time):
        db = get_connection()
        cursor = db.cursor()
        cursor.callproc("addAppointment", (patient_name, clinician_name, date_time))
        db.commit()
        result_code = None
        for result in cursor.stored_results():
            row = result.fetchone()
            if row:
                result_code = row[0]
        cursor.close()
        db.close()
        return result_code

    @staticmethod
    def delete_appointment(patient_name, date_time):
        db = get_connection()
        cursor = db.cursor()
        cursor.callproc("deleteAppointment", (patient_name, date_time))
        db.commit()
        result_code = None
        for result in cursor.stored_results():
            row = result.fetchone()
            if row:
                result_code = row[0]
        cursor.close()
        db.close()
        return result_code

    @staticmethod
    def update_notes(user_id, patient_name, date_time, notes):
        db = get_connection()
        cursor = db.cursor()
        cursor.callproc("updateAppointmentNotes", (user_id, patient_name, date_time, notes))
        db.commit()
        result_code = None
        for result in cursor.stored_results():
            row = result.fetchone()
            if row:
                result_code = row[0]
        cursor.close()
        db.close()
        return result_code

    @staticmethod
    def update_appointment_datetime(patient_name, old_date_time, new_date_time):
        db = get_connection()
        cursor = db.cursor()
        try:
            cursor.callproc(
                "updateAppointmentDateTime", (patient_name, old_date_time, new_date_time)
            )
        except mysql.connector.Error as e:
            cursor.close()
            db.close()
            raise ValueError(f"Invalid appointment data: {e}")
        db.commit()
        result_code = None
        for result in cursor.stored_results():
            row = result.fetchone()
            if row:
                result_code = row[0]
        cursor.close()
        db.close()
        return result_code

class ReportDal:
    @staticmethod
    def get_charges_summary():
        summary = []
        db = get_connection()
        cursor = db.cursor()
        cursor.callproc("getPendingChargesSUM")
        for result in cursor.stored_results():
            for item in result.fetchall():
                summary.append(ChargeSummaryObject(item[0], item[1]))
        cursor.close()
        db.close()
        return summary
