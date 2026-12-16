from cgi_error import CgiError


class HomeController:
    def __init__(self, request: dict):
        self.request = request

    def index(self):
        err_param = self.request.get("query_params", {}).get("err")
        if err_param is not None:
            try:
                code = int(err_param)
            except ValueError:
                code = 400
            raise CgiError(code, "Error triggered by query param")
        return (
            '<a href="/?err=404">404</a><br>'
            f'<a href="/{"-" * 160}">414</a>'
        )

    def action(self):
        return self.request
