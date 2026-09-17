USE `PMS`;

DROP PROCEDURE IF EXISTS updateAppointmentDateTime;

DELIMITER $$

CREATE PROCEDURE updateAppointmentDateTime(IN p_PatientName VARCHAR(50), IN p_OldDateTime DATETIME, IN p_NewDateTime DATETIME)
BEGIN
    DECLARE foundPatientID INT;
    DECLARE v_ClinicianID INT;
    SET foundPatientID = getPatientID(p_PatientName);

    SELECT ClinicianID INTO v_ClinicianID
    FROM Appointments 
    WHERE PatientID = foundPatientID AND DateTime = p_OldDateTime;

    IF foundPatientID = -1 THEN
        SELECT -1 AS ResultCode;        
    ELSEIF v_ClinicianID IS NULL THEN
        SELECT 0 AS ResultCode;
    ELSEIF EXISTS (SELECT 1 FROM Appointments WHERE PatientID = foundPatientID AND DateTime = p_NewDateTime) THEN
        SELECT -2 AS ResultCode;
    ELSEIF EXISTS (SELECT 1 FROM Appointments WHERE ClinicianID = v_ClinicianID AND DateTime = p_NewDateTime) THEN
        SELECT -3 AS ResultCode;
    ELSE
        UPDATE Appointments
        SET DateTime = p_NewDateTime
        WHERE PatientID = foundPatientID AND DateTime = p_OldDateTime;
        
        SELECT 1 AS ResultCode;
    END IF;
END$$

DELIMITER ;