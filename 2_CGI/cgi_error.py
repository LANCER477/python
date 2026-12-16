HTTP_STATUS_PHRASES = {
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    405: "Method Not Allowed",
    414: "URI Too Long",
    500: "Internal Server Error",
}


class CgiError(Exception):
    def __init__(self, code: int = 500, message: str = "", phrase: str | None = None):
        self.code = code
        self.phrase = phrase or HTTP_STATUS_PHRASES.get(code, "Error")
        self.message = message
        super().__init__(str(self))

    def __str__(self) -> str:
        if self.message:
            return f"CgiError {self.code}: {self.phrase} ({self.message})"
        return f"CgiError {self.code}: {self.phrase}"
