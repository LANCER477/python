class HomeController:
    def __init__(self, request: dict):
        self.request = request

    def index(self):
        return self.request

    def action(self):
        return self.request
