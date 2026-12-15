#!C:/Users/maksi/anaconda3/python.exe
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qsl, urlsplit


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


def run_cgi() -> None:
    query_string = os.environ.get("QUERY_STRING", "")
    result = parse_query_params(query_string)
    print("Content-Type: application/json; charset=utf-8")
    print()
    print(json.dumps(result, ensure_ascii=False, indent=4))


class QueryParamsHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return

        parsed = urlsplit(self.path)
        query = "access-token=123"
        if parsed.query:
            query += "&" + parsed.query

        result = parse_query_params(query)
        body = json.dumps(result, ensure_ascii=False, indent=4).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run_local_server(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = HTTPServer((host, port), QueryParamsHandler)
    print(f"Server running at http://{host}:{port}/?x=10&x=20&y=30")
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
