from datetime import datetime


class User :
    def __init__(self, row:dict|None=None,
                 id:str|None=None, name:str|None=None, email:str|None=None,
                 created_at:str|datetime|None=None, deleted_at:str|datetime|None=None
                ):
        row = row or {}
        self.id = _t if (_t := row.get("id", row.get("user_id"))) is not None else id
        self.name = _t if (_t := row.get("name", row.get("user_name"))) is not None else name
        if self.name is None: raise ValueError("Missing required argument 'name'")
        self.email = _t if (_t := row.get("email", row.get("user_email"))) is not None else email
        self.created_at = _t if (_t := row.get("created_at", row.get("user_created_at"))) is not None else created_at
        self.deleted_at = _t if (_t := row.get("deleted_at", row.get("user_deleted_at"))) is not None else deleted_at

    def __json__(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "created_at": self.created_at.isoformat() if isinstance(self.created_at, datetime) else self.created_at,
            "deleted_at": self.deleted_at.isoformat() if isinstance(self.deleted_at, datetime) else self.deleted_at,
        }
