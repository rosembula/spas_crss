from werkzeug.security import generate_password_hash, check_password_hash
from database.db import get_db


class User:

    @staticmethod
    def create(username, email, password, role):
        db = get_db()

        hashed_password = generate_password_hash(password)

        db.execute(
            """
            INSERT INTO users (username, email, password, role)
            VALUES (?, ?, ?, ?)
            """,
            (username, email, hashed_password, role)
        )

        db.commit()

    @staticmethod
    def find_by_email(email):
        db = get_db()

        return db.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

    @staticmethod
    def verify_password(user, password):
        return check_password_hash(user["password"], password)