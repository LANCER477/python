class UserRole:
    def __init__(
        self,
        row: dict | None = None,
        id: str | None = None,
        description: str | None = None,
        privileges: str | None = None,
    ):
        row = row or {}
        self.id = _t if (_t := row.get("id", row.get("user_role_id"))) is not None else id
        self.description = _t if (_t := row.get("description", row.get("user_role_description"))) is not None else description
        self.privileges = _t if (_t := row.get("privileges", row.get("user_role_privileges"))) is not None else privileges

    def __json__(self) -> dict:
        return {
            "id": self.id,
            "description": self.description,
            "privileges": self.privileges,
        }
