from data.entities.user import User
from data.entities.user_role import UserRole


class UserAccess:
    def __init__(
        self,
        row: dict | None = None,
        id: str | None = None,
        user_id: str | None = None,
        login: str | None = None,
        salt: str | None = None,
        dk: str | None = None,
        role_id: str | None = None,
        user: User | None = None,
        role: UserRole | None = None,
    ):
        row = row or {}
        self.id = _t if (_t := row.get("id", row.get("user_access_id"))) is not None else id
        self.user_id = _t if (_t := row.get("user_id")) is not None else user_id
        self.login = _t if (_t := row.get("login", row.get("user_access_login"))) is not None else login
        self.salt = _t if (_t := row.get("salt", row.get("user_access_salt"))) is not None else salt
        self.dk = _t if (_t := row.get("dk", row.get("user_access_dk"))) is not None else dk
        self.role_id = _t if (_t := row.get("role_id", row.get("user_role_id"))) is not None else role_id
        self.user = user if user is not None else (User(row) if ("user_name" in row or "name" in row) else None)
        self.role = role if role is not None else (UserRole(row) if ("user_role_description" in row or "description" in row) else None)

    def __json__(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "login": self.login,
            "salt": self.salt,
            "dk": self.dk,
            "role_id": self.role_id,
            "user": self.user,
            "role": self.role,
        }
