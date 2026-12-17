from cgi_error import CgiError
from models.rest.rest_meta import RestMeta
from models.rest.rest_response import RestResponse


class UserController:
    def __init__(self, request: dict):
        self.request = request

    def serve(self):
        method = self.request.get("method", "GET")
        handler = getattr(self, f"do_{method.lower()}", None)
        if not callable(handler):
            raise CgiError(
                405,
                f"{self.__class__.__name__} has no handler for method '{method}' method",
            )
        return handler()

    # def do_get(self):
    #     return self.request

    def do_post(self):
        return self.request.get("body")

    def do_put(self):
        return RestResponse(
            meta=RestMeta(
                service="Users API",
                links={
                    "self": "PUT /user",
                    "auth": "GET /user",
                    "register": "POST /user",
                    "update": "PUT /user",
                },
            ),
            data="Test Data",
        )

    def action(self):
        return self.request
