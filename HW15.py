#!C:/Users/maksi/anaconda3/python.exe
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qsl, urlsplit


def format_header_name(env_key: str) -> str:
    return "-".join(part.capitalize() for part in env_key[5:].split("_"))


def parse_query_params(query_string: str) -> dict[str, str | list[str]]:
    params: dict[str, str | list[str]] = {}
    for key, value in parse_qsl(query_string, keep_blank_values=True):
        if key == "access-token":
            continue
        if key in params:
            existing = params[key]
            if isinstance(existing, list):
                existing.append(value)
            else:
                params[key] = [existing, value]
        else:
            params[key] = value
    return params


class CgiRequest:
    def __init__(self, env: dict[str, str]):
        self.headers: dict[str, str] = {
            format_header_name(k): v
            for k, v in env.items()
            if k.startswith("HTTP_")
        }
        self.method: str = env.get("REQUEST_METHOD", "GET")
        request_uri = env.get("REQUEST_URI", "/")
        self.path: str = request_uri.split("?", 1)[0]

        raw_parts = self.path.lstrip("/").split("/", 2)
        self.path_parts: list[str] = raw_parts if raw_parts != [""] else []
        self.path_action: str | None = (
            self.path_parts[1]
            if len(self.path_parts) > 1 and self.path_parts[1]
            else None
        )
        self.path_id: str | None = (
            self.path_parts[2]
            if len(self.path_parts) > 2 and self.path_parts[2]
            else None
        )
        self.query_params: dict[str, str | list[str]] = parse_query_params(
            env.get("QUERY_STRING", "")
        )

    def to_dict(self) -> dict:
        return {
            "headers": self.headers,
            "path": self.path,
            "path_parts": self.path_parts,
            "query_params": self.query_params,
            "path_action": self.path_action,
            "path_id": self.path_id,
            "method": self.method,
        }


def run_cgi() -> None:
    req = CgiRequest(dict(os.environ))
    print("Content-Type: application/json; charset=utf-8")
    print()
    print(json.dumps(req.to_dict(), ensure_ascii=False, indent=4))


class CgiRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return

        parsed = urlsplit(self.path)
        query = "access-token=123"
        if parsed.query:
            query += "&" + parsed.query

        env: dict[str, str] = {}
        for header, value in self.headers.items():
            env["HTTP_" + header.upper().replace("-", "_")] = value
        env["REQUEST_METHOD"] = self.command
        env["REQUEST_URI"] = self.path
        env["QUERY_STRING"] = query

        req = CgiRequest(env)
        body = json.dumps(req.to_dict(), ensure_ascii=False, indent=4).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run_local_server(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = HTTPServer((host, port), CgiRequestHandler)
    print(f"Server running at http://{host}:{port}/user/action?x=10&x=20&y=30")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    if "REQUEST_METHOD" in os.environ:
        run_cgi()
    else:
        run_local_server()
