from cgi_error import CgiError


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
        return {
            "status": "200 OK",
            "method": "PUT",
            "data": self.request.get("body"),
        }

    def action(self):
        return self.request
