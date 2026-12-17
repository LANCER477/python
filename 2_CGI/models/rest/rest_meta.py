import time


class RestMeta:
    def __init__(self, service: str = "", cache: int = 0, server_time: float | None = None):
        self.service = service
        self.time = server_time if server_time is not None else time.time()
        self.cache = cache

    def to_json(self) -> dict:
        return {
            "service": self.service,
            "time": self.time,
            "cache": self.cache,
        }
