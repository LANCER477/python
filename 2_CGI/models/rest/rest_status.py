class RestStatus:
    def __init__(self, is_ok: bool = True, code: int = 200, phrase: str = "OK"):
        self.is_ok = is_ok
        self.code = code
        self.phrase = phrase

    def to_json(self) -> dict:
        return {
            "isOk": self.is_ok,
            "code": self.code,
            "phrase": self.phrase,
        }

    __json__ = to_json
