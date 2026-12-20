 #!C:/Users/maksi/anaconda3/python.exe
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


def format_header_name(name: str) -> str:
    if name.startswith("HTTP_"):
        name = name[5:]
    parts = name.replace("_", "-").split("-")
    return "-".join(part.capitalize() for part in parts if part)


def build_headers_from_pairs(pairs: list[tuple[str, str]]) -> dict[str, str | list[str]]:
    headers: dict[str, str | list[str]] = {}
    for raw_key, value in pairs:
        key = format_header_name(raw_key)
        if key in headers:
            existing = headers[key]
            if isinstance(existing, list):
                existing.append(value)
            else:
                headers[key] = [existing, value]
        else:
            headers[key] = value
    return headers


def build_headers_from_env(env: dict[str, str]) -> dict[str, str | list[str]]:
    headers: dict[str, str | list[str]] = {}
    for key, value in env.items():
        if not key.startswith("HTTP_"):
            continue
        name = format_header_name(key)
        if ", " in value and name not in ("Accept", "Accept-Encoding", "Accept-Language", "User-Agent"):
            headers[name] = [part.strip() for part in value.split(", ")]
        else:
            headers[name] = value
    return headers


def run_cgi() -> None:
    headers = build_headers_from_env(dict(os.environ))
    print("Content-Type: application/json; charset=utf-8")
    print()
    print(json.dumps({"headers": headers}, ensure_ascii=False, indent=4))


class MultiHeadersHandler(BaseHTTPRequestHandler):
    def _handle(self) -> None:
        if self.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return

        headers = build_headers_from_pairs(list(self.headers.items()))
        body = json.dumps({"headers": headers}, ensure_ascii=False, indent=4).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        self._handle()

    def do_POST(self) -> None:
        self._handle()


def run_local_server(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = HTTPServer((host, port), MultiHeadersHandler)
    print(f"Server running at http://{host}:{port}/")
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
