DROP DATABASE IF EXISTS `PMS`;
CREATE DATABASE IF NOT EXISTS `PMS`;
USE `PMS`;

DROP TABLE IF EXISTS `Clinicians`;

CREATE TABLE `Clinicians` (
	`ID` int NOT NULL AUTO_INCREMENT,
    `Name` varchar(50) NOT NULL,
    PRIMARY KEY (`ID`)
);

INSERT INTO `Clinicians` (`Name`) VALUES
	('Mazen'),
    ('Gloria'),
    ('William');
    
DROP TABLE IF EXISTS `Patients`;

CREATE TABLE `Patients` (
	`ID` int NOT NULL AUTO_INCREMENT,
    `Name` varchar(50) NOT NULL,
    `Address` varchar(50) DEFAULT NULL,
    `Phone` char(12) DEFAULT NULL,
    `DOB` DATE NOT NULL,
    `PendingCharges` DECIMAL(7,2) DEFAULT 0.00, 
    PRIMARY KEY (`ID`)
);

INSERT INTO `Patients` (`Name`, `Address`, `Phone`, `DOB`, `PendingCharges`) VALUES
	('Michael Jones', '475 Highland Dr', '777-200-7569', '2007-10-17', 150.00),
	('Linda Williams', '251 Cedar Ln', '141-833-1430', '1963-08-26', 0.00),
	('John Davis', '142 Cedar Ln', '398-462-2067', '1961-10-07', 45.50),
	('Robert Martinez', '563 Pine Rd', '824-210-2615', '2006-11-20', 200.00),
	('James Smith', '155 Park Way', '373-791-8129', '1974-12-26', 12.75),
	('Mary Martinez', '451 Highland Dr', '202-911-7874', '2000-05-20', 500.00),
	('Mary Jones', '987 Cedar Ln', '344-280-6913', '2005-06-24', 0.00),
	('Patricia Smith', '475 Park Way', '537-972-6621', '1956-06-16', 75.25),
	('Jennifer Smith', '292 Oak Ave', '820-492-7780', '1961-05-17', 120.00),
	('Michael Rodriguez', '206 Maple St', '488-179-1059', '1970-09-14', 35.00);

DROP TABLE IF EXISTS `Appointments`;

CREATE TABLE `Appointments` (
    `PatientID` int NOT NULL,
    `ClinicianID` int NOT NULL,
    `DateTime` DATETIME NOT NULL,
    `ConfirmedAppt` BOOLEAN DEFAULT 0,
    `Notes` TEXT DEFAULT NULL,
    PRIMARY KEY (`PatientID`, `DateTime`),
    FOREIGN KEY (`PatientID`) REFERENCES `Patients` (`ID`)
		ON DELETE CASCADE,
    FOREIGN KEY (`ClinicianID`) REFERENCES `Clinicians` (`ID`)
);

INSERT INTO `Appointments` (`PatientID`, `ClinicianID`, `DateTime`, `ConfirmedAppt`) VALUES
	(1, 1, '2024-06-01 09:00:00', 1),
	(2, 2, '2024-06-01 10:00:00', 1),
	(3, 3, '2024-06-01 11:00:00', 1),
	(4, 1, '2024-06-01 13:00:00', 0),
	(5, 2, '2024-06-01 14:00:00', 1),
	(6, 3, '2024-06-01 15:00:00', 1),
	(7, 1, '2024-06-02 09:00:00', 1),
	(8, 2, '2024-06-02 10:00:00', 0),
	(9, 3, '2024-06-02 11:00:00', 1),
	(10, 1, '2024-06-02 13:00:00', 1),
	(1, 2, '2024-06-03 08:30:00', 1),
	(2, 3, '2024-06-03 09:30:00', 1),
	(3, 1, '2024-06-03 10:30:00', 0),
	(4, 2, '2024-06-03 14:00:00', 1),
	(5, 3, '2024-06-03 15:00:00', 1),
	(6, 1, '2024-06-04 09:00:00', 1),
	(7, 2, '2024-06-04 10:00:00', 1),
	(8, 3, '2024-06-04 11:00:00', 0),
	(9, 1, '2024-06-04 13:00:00', 1),
	(10, 2, '2024-06-04 14:00:00', 1),
	(1, 3, '2024-06-05 08:00:00', 1),
	(2, 1, '2024-06-05 09:00:00', 1),
	(3, 2, '2024-06-05 10:00:00', 0),
	(4, 3, '2024-06-05 11:00:00', 1),
	(5, 1, '2024-06-05 13:00:00', 1),
	(6, 2, '2024-06-06 09:00:00', 1),
	(7, 3, '2024-06-06 10:00:00', 1),
	(8, 1, '2024-06-06 11:00:00', 1),
	(9, 2, '2024-06-06 13:00:00', 0),
	(10, 3, '2024-06-06 14:00:00', 1);

DROP TABLE IF EXISTS `Users`;

CREATE TABLE `Users` (
	`ID` int NOT NULL AUTO_INCREMENT,
    `Username` varchar(50) NOT NULL UNIQUE,
    `Password` varchar(50) NOT NULL,
    `Role` ENUM('PCC', 'Clinician') NOT NULL,
    `ClinicianID` int DEFAULT NULL,
    PRIMARY KEY (`ID`),
    FOREIGN KEY (`ClinicianID`) REFERENCES `Clinicians` (`ID`)
);

INSERT INTO `Users` (`Username`, `Password`, `Role`, `ClinicianID`) VALUES
	('grangel', 'pass132', 'Clinician', 2),
    ('wlee', 'pass213', 'Clinician', 3),
	('melhosseiny', 'pass321', 'Clinician', 1),
    ('rnunez', 'pass123', 'PCC', NULL);
    
SET SQL_SAFE_UPDATES = 0;

/* Views */

CREATE VIEW `All Appointments` AS
SELECT
	a.DateTime AS `Appointment Time`,
    p.Name AS `Patient Name`,
    c.Name AS `Clinician Name`,
    a.ConfirmedAppt,
    a.Notes
FROM Appointments a
JOIN Patients p ON a.PatientID = p.ID
JOIN Clinicians c ON a.ClinicianID = c.ID
ORDER BY a.DateTime ASC;

CREATE OR REPLACE VIEW `Sum of Pending Charges` AS
SELECT 
    Name AS `Patient Name`, 
    PendingCharges AS `Outstanding Balance`
FROM Patients
ORDER BY PendingCharges DESC;

DROP FUNCTION IF EXISTS getPatientID;
DROP FUNCTION IF EXISTS getClinicianID;
DROP FUNCTION IF EXISTS checkAppointmentExists;

/* Functions */

DELIMITER $$

CREATE FUNCTION getPatientID(PatientName VARCHAR(50))
RETURNS INT DETERMINISTIC
BEGIN
	DECLARE foundPatientID INT;
    SELECT ID INTO foundPatientID
    FROM Patients
    WHERE Name = PatientName;

    IF foundPatientID is null
	THEN SET foundPatientID = -1;
    END IF;

    RETURN foundPatientID;
END$$

CREATE FUNCTION getClinicianID(ClinicianName VARCHAR(50))
RETURNS INT DETERMINISTIC
BEGIN
	DECLARE foundClinicianID INT;
    SELECT ID INTO foundClinicianID
    FROM Clinicians
    WHERE Name = ClinicianName;
    
    IF foundClinicianID is null
    THEN SET foundClinicianID = -1;
    END IF;
    
    RETURN foundClinicianID;
END$$

CREATE FUNCTION checkAppointmentExists(p_PatientName VARCHAR(50), p_DateTime DATETIME) 
RETURNS BOOLEAN DETERMINISTIC 
BEGIN 
    DECLARE foundPatientID INT; 
    DECLARE existsFlag BOOLEAN;
    SELECT getPatientID(p_PatientName) INTO foundPatientID; 

    IF EXISTS (SELECT 1 FROM Appointments WHERE PatientID = foundPatientID AND DateTime = p_DateTime) THEN
        SET existsFlag = TRUE;
    ELSE
        SET existsFlag = FALSE;
    END IF;

    RETURN existsFlag; 
END$$

DELIMITER ;

/* Procedures */

    /* Gets */
DROP PROCEDURE IF EXISTS getPatientNames;
DROP PROCEDURE IF EXISTS getClinicianNames;
DROP PROCEDURE IF EXISTS getAppointmentList;
DROP PROCEDURE IF EXISTS getPendingChargesSUM;
DROP PROCEDURE IF EXISTS sp_Login;

DELIMITER $$

CREATE PROCEDURE getPatientNames()
BEGIN
    SELECT Name FROM Patients ORDER BY Name ASC;
END$$

CREATE PROCEDURE getClinicianNames()
BEGIN
    SELECT Name FROM Clinicians ORDER BY Name ASC;
END$$

CREATE PROCEDURE getAppointmentList(IN p_ClinicianID INT)
BEGIN
    IF p_ClinicianID IS NULL THEN
        SELECT * FROM `All Appointments`;
    ELSE
        SELECT a.DateTime, p.Name, c.Name, a.ConfirmedAppt, a.Notes
        FROM Appointments a
        JOIN Patients p ON a.PatientID = p.ID
        JOIN Clinicians c ON a.ClinicianID = c.ID
        WHERE a.ClinicianID = p_ClinicianID
        ORDER BY a.DateTime ASC;
    END IF;
END$$

CREATE PROCEDURE getPendingChargesSUM()
BEGIN
	SELECT * FROM `Sum of Pending Charges`;
END$$

CREATE PROCEDURE sp_Login(IN p_Username VARCHAR(50), IN p_Password VARCHAR(50))
BEGIN
    SELECT ID, Role, ClinicianID FROM Users 
    WHERE Username = p_Username AND Password = p_Password;
END$$

DELIMITER ;

    /* Additions */

DROP PROCEDURE IF EXISTS addPatient;
DROP PROCEDURE IF EXISTS addAppointment;

DELIMITER $$

CREATE PROCEDURE addPatient(IN p_Name VARCHAR(50), IN p_Address VARCHAR(50), IN p_Phone CHAR(12), IN p_DOB DATE)
BEGIN
    DECLARE duplicate INT;

    SELECT COUNT(*) 
    FROM Patients 
    WHERE Name = p_Name AND DOB = p_DOB 
    INTO duplicate;

    IF duplicate > 0 THEN
        SELECT 0 AS ResultCode; 
    ELSE
        INSERT INTO Patients (Name, Address, Phone, DOB) 
        VALUES (p_Name, p_Address, p_Phone, p_DOB);
        
        SELECT 1 AS ResultCode;
    END IF;
END$$

CREATE PROCEDURE addAppointment(IN p_PatientName VARCHAR(50), IN p_ClinicianName VARCHAR(50), IN p_DateTime DATETIME)
BEGIN
    DECLARE foundPatientID INT;
    DECLARE foundClinicianID INT;

    SET foundPatientID = getPatientID(p_PatientName);
    SET foundClinicianID = getClinicianID(p_ClinicianName);


    IF checkAppointmentExists(p_PatientName, p_DateTime) = TRUE THEN
        SELECT 0 AS ResultCode;
	ELSEIF EXISTS (SELECT 1 FROM Appointments WHERE ClinicianID = foundClinicianID AND DateTime = p_DateTime) THEN
        SELECT -3 AS ResultCode;
    ELSE
        INSERT INTO Appointments (PatientID, ClinicianID, DateTime) 
        VALUES (foundPatientID, foundClinicianID, p_DateTime);
        SELECT 1 AS ResultCode;
    END IF;
END$$

DELIMITER ;

    /* Updates */

DROP PROCEDURE IF EXISTS updateAppointmentNotes;
DROP PROCEDURE IF EXISTS updateAppointmentDateTime;

DELIMITER $$

CREATE PROCEDURE updateAppointmentNotes(IN p_UserID INT, IN p_PatientName VARCHAR(50), IN p_DateTime DATETIME, IN p_NewNotes TEXT)
BEGIN
    DECLARE foundPatientID INT;
    DECLARE userRole VARCHAR(50);
    
    SET foundPatientID = getPatientID(p_PatientName);
    SELECT Role INTO userRole FROM Users WHERE ID = p_UserID;
    
    IF userRole != 'Clinician' OR userRole IS NULL THEN
        SELECT -1 AS ResultCode;
	
    ELSEIF foundPatientID = -1 THEN
        SELECT -2 AS ResultCode;
        
    ELSEIF checkAppointmentExists(p_PatientName, p_DateTime) = FALSE THEN
        SELECT 0 AS ResultCode;
        
    ELSE
        UPDATE Appointments 
        SET Notes = p_NewNotes 
        WHERE PatientID = foundPatientID AND DateTime = p_DateTime;
        SELECT 1 AS ResultCode;
    END IF;
END$$

CREATE PROCEDURE updateAppointmentDateTime(IN p_PatientName VARCHAR(50), IN p_OldDateTime DATETIME, IN p_NewDateTime DATETIME)
BEGIN
    DECLARE foundPatientID INT;
    DECLARE clinicianID INT;
    SET foundPatientID = getPatientID(p_PatientName);

    SELECT ClinicianID INTO clinicianID 
    FROM Appointments 
    WHERE PatientID = foundPatientID AND DateTime = p_OldDateTime;

    IF foundPatientID = -1 THEN
        SELECT -1 AS ResultCode;        
    ELSEIF clinicianID IS NULL THEN
        SELECT 0 AS ResultCode;
    ELSEIF EXISTS (SELECT 1 FROM Appointments WHERE PatientID = foundPatientID AND DateTime = p_NewDateTime) THEN
        SELECT -2 AS ResultCode;
    ELSEIF EXISTS (SELECT 1 FROM Appointments WHERE ClinicianID = clinicianID AND DateTime = p_NewDateTime) THEN
        SELECT -3 AS ResultCode;
    ELSE
        UPDATE Appointments
        SET DateTime = p_NewDateTime
        WHERE PatientID = foundPatientID AND DateTime = p_OldDateTime;
        
        SELECT 1 AS ResultCode;
    END IF;
END$$

DELIMITER ;

    /* Deletions */
    
DROP PROCEDURE IF EXISTS deletePatient;
DROP PROCEDURE IF EXISTS deleteAppointment;
    
DELIMITER $$

CREATE PROCEDURE deletePatient(IN p_PatientName VARCHAR(50))
BEGIN
    DECLARE foundPatientID INT;
    SET foundPatientID = getPatientID(p_PatientName);

    IF foundPatientID = -1 THEN
        SELECT 0 AS ResultCode;
    ELSE
        DELETE FROM Patients WHERE ID = foundPatientID;
        SELECT 1 AS ResultCode;
    END IF;
END$$

CREATE PROCEDURE deleteAppointment(IN p_PatientName VARCHAR(50), IN p_DateTime DATETIME)
BEGIN
    DECLARE foundPatientID INT;
    SET foundPatientID = getPatientID(p_PatientName);

    IF checkAppointmentExists(p_PatientName, p_DateTime) = FALSE THEN
        SELECT 0 AS ResultCode;
    ELSE
        DELETE FROM Appointments 
        WHERE PatientID = foundPatientID AND DateTime = p_DateTime;
        SELECT 1 AS ResultCode;
    END IF;
END$$

DELIMITER ;
    