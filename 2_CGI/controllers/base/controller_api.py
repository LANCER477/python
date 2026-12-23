from controllers.base.controller_base import ControllerBase
from models.rest.rest_meta import RestMeta
from models.rest.rest_response import RestResponse
from models.rest.rest_status import RestStatus
import json
import os
import sys


class ControllerApi(ControllerBase) :

    def service(self) :
        method = self.request.get("method", "GET")
        handler = getattr(self, f"do_{method.lower()}", None)
        if not callable(handler) :
            self.send_rest(
                RestResponse(
                    RestStatus(False, 405, "Method Not Allowed"),
                    self.meta if hasattr(self, 'meta') else RestMeta("API base"),
                    f"{self.__class__.__name__} has no handler for '{method}' method",
                )
            )
            return
        handler()


    def send_rest(self, resp, headers:dict|None = None) :
        if not isinstance(resp, RestResponse) :
            resp = RestResponse.Ok(
                self.meta if hasattr(self, 'meta') else RestMeta("API base"),
                resp)

        j = json.dumps(
            resp,
            default=lambda obj: obj.__json__() if hasattr(obj, '__json__') else obj
        )
        if headers is not None :
            print(*(f"{k}: {v}" for k,v in headers.items() if k!='Content-Type'), sep='\n')
        print('Content-Type: application/json; charset=utf-8\n')
        print(j)
        sys.stdout.flush()  # Передаємо буфер обміну
        os._exit(0)         # Примусово зупиняємо скрипт


    def send401(self, dev_message:str|None = None) :
        self.send_rest(
            RestResponse(
                RestStatus(False, 401, "Unauthorized"),
                self.meta if hasattr(self, 'meta') else RestMeta("API base"),
                dev_message),
            {'WWW-Authenticate': 'Basic realm="personal"'}
        )


# ТЗ: розробити систему винятків з передачею HTTP-статусів
