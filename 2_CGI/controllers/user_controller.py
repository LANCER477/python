import base64
import json
import os
import mysql.connector
from data.accessors.user_accessor import UserAccessor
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

    def _connect_db(self):
        db_json_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "..", "..", "db.json"
        )
        with open(db_json_path, "r", encoding="utf-8") as file:
            ini_data = json.load(file)
        return mysql.connector.connect(**ini_data)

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

    def do_get(self):
        auth_header = self.request.get("headers", {}).get("Authorization", "")
        if isinstance(auth_header, list):
            auth_header = auth_header[0]
        if not auth_header:
            return RestResponse(
                status=RestStatus(is_ok=False, code=401, phrase="Unauthorized"),
                meta=RestMeta(service="Users API", links=self.links),
                data="Missing Authorization header",
            )
        scheme = "Basic "
        if not auth_header.startswith(scheme):
            return RestResponse(
                status=RestStatus(is_ok=False, code=401, phrase="Unauthorized"),
                meta=RestMeta(service="Users API", links=self.links),
                data=f"Authorization scheme '{scheme.strip()}' required",
            )
        try:
            credentials = base64.b64decode(auth_header[len(scheme):]).decode("utf-8")
            login, password = credentials.split(":", 1)
        except Exception as err:
            return RestResponse(
                status=RestStatus(is_ok=False, code=400, phrase="Bad Request"),
                meta=RestMeta(service="Users API", links=self.links),
                data=f"Invalid Basic credentials: {err}",
            )

        db_connection = None
        try:
            db_connection = self._connect_db()
            accessor = UserAccessor(db_connection)
            token = accessor.authenticate(login, password)
        except Exception as err:
            return RestResponse(
                status=RestStatus(is_ok=False, code=500, phrase="Internal Server Error"),
                meta=RestMeta(service="Users API", links=self.links),
                data=str(err),
            )
        finally:
            if db_connection is not None:
                db_connection.close()

        if token is None:
            return RestResponse(
                status=RestStatus(is_ok=False, code=401, phrase="Unauthorized"),
                meta=RestMeta(service="Users API", links=self.links),
                data="Credentials rejected",
            )

        return RestResponse(
            meta=RestMeta(service="Users API", links=self.links),
            data=token,
        )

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
        auth_header = self.request.get("headers", {}).get("Authorization", "")
        if isinstance(auth_header, list):
            auth_header = auth_header[0]
        if not auth_header:
            return RestResponse(
                status=RestStatus(is_ok=False, code=401, phrase="Unauthorized"),
                meta=RestMeta(
                    service="Users API: Update user's data",
                    links=self.links,
                ),
                data="Missing required header 'Authorization'",
            )
        scheme = "Bearer "
        if not auth_header.startswith(scheme):
            return RestResponse(
                status=RestStatus(is_ok=False, code=401, phrase="Unauthorized"),
                meta=RestMeta(
                    service="Users API: Update user's data",
                    links=self.links,
                ),
                data="Authorization scheme 'Bearer' required",
            )
        token = auth_header[len(scheme):]
        db_connection = None
        try:
            db_connection = self._connect_db()
            accessor = UserAccessor(db_connection)
            user_data = accessor.authorize(token)
        except Exception as err:
            return RestResponse(
                status=RestStatus(is_ok=False, code=500, phrase="Internal Server Error"),
                meta=RestMeta(
                    service="Users API: Update user's data",
                    links=self.links,
                ),
                data=str(err),
            )
        finally:
            if db_connection is not None:
                db_connection.close()

        if user_data is None or isinstance(user_data, Exception):
            return RestResponse(
                status=RestStatus(is_ok=False, code=401, phrase="Unauthorized"),
                meta=RestMeta(
                    service="Users API: Update user's data",
                    links=self.links,
                ),
                data="Token rejected" if user_data is None else str(user_data),
            )

        return RestResponse(
            meta=RestMeta(
                service="Users API: Update user's data",
                links=self.links,
            ),
            data=user_data,
        )

    def action(self):
        return self.request
