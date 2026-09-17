import bcrypt
import dal


class PatientManager:
    @staticmethod
    def get_patient_names():
        return dal.PatientDal.get_patient_names()

    @staticmethod
    def add_patient(name, address, phone, dob):
        if not name or not dob:
            return "Error: Name and Date of Birth are required."
        if len(phone) != 12:
            return "Error: Phone must be in 000-000-0000 format (12 characters)."

        try:
            result = dal.PatientDal.add_patient(name, address, phone, dob)
        except ValueError as e:
            return f"Error: {e}"

        if result == 1:
            return "Success: Patient added successfully."
        elif result == 0:
            return "Error: A patient with this name and DOB already exists."
        return "Error: An unknown error occurred while adding the patient."


class ClinicianManager:
    @staticmethod
    def get_clinician_names():
        return dal.ClinicianDal.get_clinician_names()


class AppointmentManager:
    @staticmethod
    def get_appointments(user_session):
        cid = user_session.get("clinician_id") if user_session.get("role") == "Clinician" else None
        return dal.AppointmentDal.get_appointment_list(cid)

    @staticmethod
    def add_appointment(patient_name, clinician_name, date_time):
        if not patient_name or not clinician_name or not date_time:
            return "Error: All fields are required."

        result = dal.AppointmentDal.add_appointment(patient_name, clinician_name, date_time)

        if result == 1:
            return "Success: Appointment scheduled."
        elif result == 0:
            return "Error: This patient already has an appointment at this time."
        elif result == -3:
            return "Error: Clinician is already booked at this time. Please choose another slot."
        return "Error: Database rejected the appointment."

    @staticmethod
    def delete_appointment(patient_name, date_time):
        if not patient_name or not date_time:
            return "Error: Patient name and time are required for deletion."

        result = dal.AppointmentDal.delete_appointment(patient_name, date_time)

        if result == 1:
            return "Success: Appointment deleted."
        elif result == 0:
            return "Error: Appointment not found."
        return "Error: Could not delete appointment."

    @staticmethod
    def update_notes(user_id, patient_name, date_time, notes):
        if not notes:
            return "Error: Notes cannot be empty."

        result = dal.AppointmentDal.update_notes(user_id, patient_name, date_time, notes)

        if result == 1:
            return "Success: Notes updated."
        elif result == -1:
            return "Error: Access Denied. Only Clinicians can update notes."
        elif result == -2:
            return "Error: Patient not found."
        elif result == 0:
            return "Error: Appointment does not exist."
        return "Error: Could not update notes."

    @staticmethod
    def update_appointment_datetime(patient_name, old_date_time, new_date_time):
        if not patient_name or not old_date_time or not new_date_time:
            return "Error: Patient name, current time, and new time are required."

        try:
            result = dal.AppointmentDal.update_appointment_datetime(
                patient_name, old_date_time, new_date_time
            )
        except ValueError as e:
            return f"Error: {e}"

        if result == 1:
            return "Success: Appointment rescheduled."
        elif result == -1:
            return "Error: Patient not found."
        elif result == 0:
            return "Error: Original appointment not found."
        elif result == -2:
            return "Error: This patient already has an appointment at the new time."
        elif result == -3:
            return "Error: Clinician is already booked at the new time."
        return "Error: Could not reschedule the appointment."


class AuthManager:
    @staticmethod
    def login(username, password):
        user = dal.get_user_for_login(username)
        if not user:
            return False, "Invalid username or password."

        stored_hash = user["password_hash"].encode("utf-8")
        if not bcrypt.checkpw(password.encode("utf-8"), stored_hash):
            return False, "Invalid username or password."

        return True, {
            "id": user["id"],
            "role": user["role"],
            "clinician_id": user["clinician_id"],
        }


class ReportManager:
    @staticmethod
    def get_charges_summary():
        return dal.ReportDal.get_charges_summary()
