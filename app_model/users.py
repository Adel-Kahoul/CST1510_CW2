import sqlite3

import bcrypt


def generate_hash(password):
    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)
    return hashed.decode("utf-8")


def is_valid_hash(password, hashed):
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def add_user(conn, name, hash_password):
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (name, hash_password) VALUES (?, ?)",
        (name, hash_password),
    )
    conn.commit()


def get_user(conn, name):
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE name = ?", (name,))
    return cur.fetchone()


def get_all_users(conn):
    cur = conn.cursor()
    cur.execute("SELECT * FROM users")
    return cur.fetchall()


def delete_user(conn, name):
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE name = ?", (name,))
    conn.commit()


def register_user(conn, username, password):
    username = username.strip()
    if username == "":
        return False, "Username cannot be empty."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    try:
        add_user(conn, username, generate_hash(password))
    except sqlite3.IntegrityError:
        return False, "That username is already taken."
    return True, "Registered. You can log in now."


def login_user(conn, username, password):
    user = get_user(conn, username.strip())
    if user is not None and is_valid_hash(password, user[2]):
        return True, "Welcome back!"
    return False, "Wrong username or password."


def migrate_users_file(conn, path):
    if not path.exists():
        return 0
    added = 0
    with open(path, "r") as file:
        for line in file:
            if not line.strip():
                continue
            name, password_hash = line.strip().split(",", 1)
            if get_user(conn, name) is None:
                add_user(conn, name, password_hash)
                added += 1
    return added