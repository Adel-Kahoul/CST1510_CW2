from app_model.users import login_user, register_user

MAX_FAILED_ATTEMPTS = 3


class UserManager:
    def __init__(self, conn):
        self.conn = conn
        self.failed_attempts = {}

    def register(self, username, password):
        return register_user(self.conn, username, password)

    def login(self, username, password):
        key = username.strip().lower()
        if self.failed_attempts.get(key, 0) >= MAX_FAILED_ATTEMPTS:
            return False, "Too many wrong attempts. This account is locked."

        ok, message = login_user(self.conn, username, password)
        if ok:
            self.failed_attempts[key] = 0
        else:
            self.failed_attempts[key] = self.failed_attempts.get(key, 0) + 1
        return ok, message

def __init__(self, conn, failed_attempts=None):
    self.conn = conn
    self.failed_attempts = failed_attempts if failed_attempts is not None else {}