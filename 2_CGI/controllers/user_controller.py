class UserController:
    def __init__(self, request: dict):
        self.request = request

    def index(self):
        return self.request

    def do_get(self):
        return self.request
