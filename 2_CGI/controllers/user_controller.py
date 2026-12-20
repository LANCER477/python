from models.rest.rest_meta import RestMeta
from models.rest.rest_response import RestResponse
from models.rest.rest_status import RestStatus


class UserController:
    def __init__(self, request: dict):
        self.request = request
        self.links = {
            "self": "",
            "auth": "GET /user",
            "register": "POST /user",
            "update": "PUT /user",
        }

    def serve(self):
        method = self.request.get("method", "GET")
        handler = getattr(self, f"do_{method.lower()}", None)
        if not callable(handler):
            return RestResponse(
                status=RestStatus(is_ok=False, code=405, phrase="Method Not Allowed"),
                meta=RestMeta(
                    service="Users API",
                    links=self.links,
                ),
                data=f"{self.__class__.__name__} has no handler for '{method}' method",
            )
        return handler()

    def do_post(self):
        content_type = self.request.get("headers", {}).get("Content-Type", "")
        if isinstance(content_type, list):
            content_type = content_type[0]
        if "multipart/form-data" in content_type.lower():
            links = {**self.links, "self": "POST /user"}
            return RestResponse(
                meta=RestMeta(
                    service="Users API",
                    links=links,
                ),
                data={
                    "content_type": content_type,
                    "body": self.request.get("body"),
                },
            )
        return self.request.get("body")

    def do_put(self):
        links = {**self.links, "self": "PUT /user"}
        return RestResponse(
            meta=RestMeta(
                service="Users API",
                links=links,
            ),
            data="Test Data",
        )

    def action(self):
        return self.request
