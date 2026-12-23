from models.rest.rest_meta import RestMeta
from models.rest.rest_status import RestStatus


class RestResponse:
    def __init__(
        self,
        status: RestStatus | None = None,
        meta: RestMeta | None = None,
        data=None,
    ):
        self.status = status or RestStatus()
        self.meta = meta or RestMeta()
        self.data = data

    @staticmethod
    def Ok(meta: RestMeta | None = None, data=None) -> "RestResponse":
        return RestResponse(RestStatus(True, 200, "OK"), meta, data)

    def to_json(self) -> dict:
        return {
            "status": self.status.to_json(),
            "meta": self.meta.to_json(),
            "data": self.data,
        }

    __json__ = to_json
