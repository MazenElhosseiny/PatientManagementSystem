import DAL

class PatientManager:
    @staticmethod
    def get_patient_names(credentials):
        return DAL.PatientDal.getPatientList(credentials)

    @staticmethod
    def add_patient(name, address, phone, dob, credentials):
        if not name or not dob:
            return "Error: Name and Date of Birth are required."
        if len(phone) != 12:
            return "Error: Phone must be in 000-000-0000 format (12 characters)."

        result = DAL.PatientDal.addPatient(name, address, phone, dob, credentials)

        if result == 1:
            return "Success: Patient added successfully."
        elif result == 0:
            return "Error: A patient with this name and DOB already exists."
        return "Error: An unknown error occurred while adding the patient."
    
class ClinicianManager:
    @staticmethod
    def get_clinician_names(credentials):
        return DAL.ClinicianDal.getClinicianList(credentials)


class AppointmentManager:
    @staticmethod
    def get_appointments(user_session, credentials):
        cid = user_session.get('clinician_id') if user_session.get('role') == 'Clinician' else None
        return DAL.AppointmentDal.getAppointmentList(cid, credentials)

    @staticmethod
    def add_appointment(patient_name, clinician_name, date_time, credentials):
        if not patient_name or not clinician_name or not date_time:
            return "Error: All fields are required."

        result = DAL.AppointmentDal.addAppointment(patient_name, clinician_name, date_time, credentials)
        
        if result == 1:
            return "Success: Appointment scheduled."
        elif result == 0:
            return "Error: This patient already has an appointment at this time."
        elif result == -3:
            return "Error: Clinician is already booked at this time. Please choose another slot."
        return "Error: Database rejected the appointment."


    @staticmethod
    def delete_appointment(patient_name, date_time, credentials):
        if not patient_name or not date_time:
            return "Error: Patient name and time are required for deletion."

        result = DAL.AppointmentDal.deleteAppointment(patient_name, date_time, credentials)

        if result == 1:
            return "Success: Appointment deleted."
        elif result == 0:
            return "Error: Appointment not found."
        return "Error: Could not delete appointment."

    @staticmethod
    def update_notes(user_id, patient_name, date_time, notes, credentials):
        if not notes:
            return "Error: Notes cannot be empty."

        result = DAL.AppointmentDal.updateNotes(user_id, patient_name, date_time, notes, credentials)

        if result == 1:
            return "Success: Notes updated."
        elif result == -1:
            return "Error: Access Denied. Only Clinicians can update notes."
        elif result == -2:
            return "Error: Patient not found."
        elif result == 0:
            return "Error: Appointment does not exist."
        return "Error: Could not update notes."

class AuthManager:
    @staticmethod
    def validate_connection(host, port, username, password):
        credentials = {
            'host': host,
            'port': port,
            'username': username,
            'password': password
        }
        success, error = DAL.validateCredentials(credentials)
        return success, error, credentials

    @staticmethod
    def login(username, password, credentials):
        user_data = DAL.login(username, password, credentials)
        if user_data:
            return True, {
                'id': user_data[0],
                'role': user_data[1],
                'clinician_id': user_data[2]
            }
        return False, "Invalid username or password."

class ReportManager:
    @staticmethod
    def get_charges_summary(credentials):
        return DAL.ReportDal.getChargesSummary(credentials)
