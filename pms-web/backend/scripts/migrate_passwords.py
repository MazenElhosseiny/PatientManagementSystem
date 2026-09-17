"""
Run once, after applying migrations/001_add_password_hash.sql and before
dropping the old Password column:

    python scripts/migrate_passwords.py

Reads each user's plaintext Password, hashes it with bcrypt, and writes
the result into PasswordHash. Safe to re-run — it skips users who
already have a PasswordHash set.
"""
import sys
import os
import bcrypt

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import get_connection


def migrate():
    db = get_connection()
    cursor = db.cursor()
    cursor.execute("SELECT ID, Password FROM Users WHERE PasswordHash IS NULL")
    rows = cursor.fetchall()

    if not rows:
        print("No users need migrating — all PasswordHash values are already set.")
        cursor.close()
        db.close()
        return

    for user_id, plaintext_password in rows:
        hashed = bcrypt.hashpw(plaintext_password.encode("utf-8"), bcrypt.gensalt())
        update_cursor = db.cursor()
        update_cursor.execute(
            "UPDATE Users SET PasswordHash = %s WHERE ID = %s",
            (hashed.decode("utf-8"), user_id),
        )
        update_cursor.close()
        print(f"Migrated user ID {user_id}")

    db.commit()
    cursor.close()
    db.close()
    print(f"Done — migrated {len(rows)} user(s). Verify, then drop the old Password column.")


if __name__ == "__main__":
    migrate()
