USE `PMS`;

-- Add the new column. Existing plaintext passwords are migrated by
-- scripts/migrate_passwords.py, not here, since bcrypt hashing has to
-- happen in application code.
ALTER TABLE `Users` ADD COLUMN `PasswordHash` VARCHAR(255) DEFAULT NULL;

-- Old plaintext-comparison login procedure is no longer used —
-- password verification now happens in Python with bcrypt.checkpw.
DROP PROCEDURE IF EXISTS sp_Login;

DELIMITER $$

CREATE PROCEDURE sp_GetUserForLogin(IN p_Username VARCHAR(50))
BEGIN
    SELECT ID, Role, ClinicianID, PasswordHash
    FROM Users
    WHERE Username = p_Username;
END$$

DELIMITER ;

-- Run scripts/migrate_passwords.py to populate PasswordHash for existing
-- users, then verify every row has a non-null PasswordHash before
-- running the line below.
-- ALTER TABLE `Users` DROP COLUMN `Password`;
