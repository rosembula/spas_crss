import sqlite3
from werkzeug.security import generate_password_hash
from getpass import getpass

conn = sqlite3.connect("instance/spas.db")

username = input("Enter admin username: ")
email = input("Enter admin email: ")
password = getpass("Enter admin password: ")

existing = conn.execute(
    "SELECT * FROM users WHERE email = ?",
    (email,)
).fetchone()

if existing:
    print("An account with this email already exists.")
else:
    hashed_password = generate_password_hash(password)

    conn.execute("""
        INSERT INTO users (username, email, password, role)
        VALUES (?, ?, ?, ?)
    """, (username, email, hashed_password, "admin"))

    conn.commit()
    print("Administrator account created successfully!")

conn.close()