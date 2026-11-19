import bcrypt
from pathlib import Path

USERS_FILE = Path(__file__).parent / "DATA" / "user.txt"


def hash_password(password):
    password_bytes = password.encode('utf-8')
    generate_salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, generate_salt)
    return hashed.decode('utf-8')


def user_exists(username, user_file=USERS_FILE):
    if not Path(user_file).exists():
        return False
    with open(user_file, "r") as f:
        return any(
            line.strip().split(",", 1)[0].lower() == username.lower()
            for line in f
            if line.strip()
        )


def register_user(username, password, user_file=USERS_FILE):
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if user_exists(username, user_file):
        return False, "Username already taken."
    with open(user_file, "a") as f:
        f.write(f"{username},{hash_password(password)}\n")
    return True, f"User '{username}' registered successfully."

def is_valid_hash(password, hashed):
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def login_user(username, password, user_file=USERS_FILE):
    if not Path(user_file).exists():
        return False, "Username not found."
    with open(user_file, "r") as f:
        for line in f:
            if not line.strip():
                continue
            stored_username, stored_hashed_password = line.strip().split(",")
            if stored_username.lower() == username.lower():
                if is_valid_hash(password, stored_hashed_password):
                    return True, "Login successful."
                return False, "Incorrect password."
    return False, "Username not found."


if __name__ == "__main__":
    while True:
        choice = input("Enter: (1) Register a new user or (2) Login or (3) Exit: ")
        if choice == "1":
            username = input("Enter your username: ")
            password = input("Enter your password: ")
            ok, message = register_user(username, password)
            print(message)
        elif choice == "2":
            registered_username = input("Enter your username: ")
            registered_password = input("Enter your password: ")
            ok, message = login_user(registered_username, registered_password)
            print(message)
        elif choice == "3":
            print("Exiting the program.")
            break


with open(USERS_FILE, "r") as f:
    for line in f:
        user_name, user_hashed_password = line.strip().split(",")
        if user_name == "adel":
            if is_valid_hash("john123", user_hashed_password):
                print("Adel logged in successfully.")
                break