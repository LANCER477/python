import time


class RestMeta:
    def __init__(
        self,
        service: str = "",
        cache: int = 0,
        links: dict[str, str] | None = None,
        server_time: float | None = None,
    ):
        self.service = service
        self.time = server_time if server_time is not None else time.time()
        self.cache = cache
        self.links = links

    def to_json(self) -> dict:
        res: dict = {
            "service": self.service,
            "time": self.time,
            "cache": self.cache,
        }
        if self.links is not None:
            res["links"] = self.links
        return res

    __json__ = to_json
