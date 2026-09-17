import mysql.connector

class PatientObject:
    def __init__(self, name, address, phone, dob, patient_id=None, pending_charges=0.00):
        self.patient_id = patient_id
        self.name = name
        self.address = address
        self.phone = phone
        self.dob = dob
        self.pending_charges = float(pending_charges)

class AppointmentObject:
    def __init__(self, appt_time, patient_name, clinician_name, confirmed, notes):
        self.appt_time = appt_time
        self.patient_name = patient_name
        self.clinician_name = clinician_name
        self.confirmed = bool(confirmed)
        self.notes = notes

class ChargeSummaryObject:
    def __init__(self, patient_name, balance):
        self.patient_name = patient_name
        self.total_charges = float(balance)


def getConnection(credentials):
    return mysql.connector.connect(
        host=credentials['host'],
        port=credentials['port'],
        user=credentials['username'],
        password=credentials['password'],
        database='PMS'
    )

def validateCredentials(credentials):
    try:
        db = getConnection(credentials)
        db.close()
        return True, None
    except Exception as e:
        return False, str(e)

def login(username, password, credentials):
    user_data = None
    db = getConnection(credentials)
    cursor = db.cursor(buffered=True)
    cursor.callproc('sp_Login', (username, password))
    for result in cursor.stored_results():
        user_data = result.fetchone()
    cursor.close()
    db.close()
    return user_data


class PatientDal:
    @staticmethod
    def getPatientList(credentials):
        patients = []
        db = getConnection(credentials)
        cursor = db.cursor()
        cursor.callproc('getPatientNames')
        for result in cursor.stored_results():
            for item in result.fetchall():
                patients.append(item[0])
        cursor.close()
        db.close()
        return patients

    @staticmethod
    def addPatient(name, address, phone, dob, credentials):
        db = getConnection(credentials)
        cursor = db.cursor()
        cursor.callproc('addPatient', (name, address, phone, dob))
        db.commit() 
        result_code = None
        for result in cursor.stored_results():
            row = result.fetchone()
            if row: result_code = row[0]
        cursor.close()
        db.close()
        return result_code
    
class ClinicianDal:
    @staticmethod
    def getClinicianList(credentials):
        clinicians = []
        db = getConnection(credentials)
        cursor = db.cursor()
        cursor.callproc('getClinicianNames')
        for result in cursor.stored_results():
            for item in result.fetchall():
                clinicians.append(item[0])
        cursor.close()
        db.close()
        return clinicians

class AppointmentDal:
    @staticmethod
    def getAppointmentList(clinician_id, credentials):
        appointments = []
        db = getConnection(credentials)
        cursor = db.cursor()
        cursor.callproc('getAppointmentList', (clinician_id,))
        for result in cursor.stored_results():
            for item in result.fetchall():
                appointments.append(AppointmentObject(item[0], item[1], item[2], item[3], item[4]))
        cursor.close()
        db.close()
        return appointments

    
    @staticmethod
    def addAppointment(patient_name, clinician_name, date_time, credentials):
        db = getConnection(credentials)
        cursor = db.cursor()
        cursor.callproc('addAppointment', (patient_name, clinician_name, date_time))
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
    def deleteAppointment(patient_name, date_time, credentials):
        db = getConnection(credentials)
        cursor = db.cursor()
        cursor.callproc('deleteAppointment', (patient_name, date_time))
        db.commit()
        result_code = None
        for result in cursor.stored_results():
            row = result.fetchone()
            if row: result_code = row[0]
        cursor.close()
        db.close()
        return result_code

    @staticmethod
    def updateNotes(user_id, patient_name, date_time, notes, credentials):
        db = getConnection(credentials)
        cursor = db.cursor()
        cursor.callproc('updateAppointmentNotes', (user_id, patient_name, date_time, notes))
        db.commit()
        result_code = None
        for result in cursor.stored_results():
            row = result.fetchone()
            if row: result_code = row[0]
        cursor.close()
        db.close()
        return result_code

class ReportDal:
    @staticmethod
    def getChargesSummary(credentials):
        summary = []
        db = getConnection(credentials)
        cursor = db.cursor()
        cursor.callproc('getPendingChargesSUM')
        for result in cursor.stored_results():
            for item in result.fetchall():
                summary.append(ChargeSummaryObject(item[0], item[1]))
        cursor.close()
        db.close()
        return summary
