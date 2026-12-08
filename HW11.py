#!C:/Users/maksi/anaconda3/python.exe
import html
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qsl, urlsplit


def build_cgi_body(env: dict[str, str]) -> str:
    lines = []
    for key, value in env.items():
        if key.startswith("HTTP_") or key in ("REQUEST_METHOD", "QUERY_STRING", "REQUEST_URI"):
            lines.append(f"{html.escape(key)} = {html.escape(value)}")

    query_string = env.get("QUERY_STRING", "")
    params = parse_qsl(query_string, keep_blank_values=True)

    body = "<br>\n".join(lines)
    if params:
        param_lines = [f"{html.escape(k)} = {html.escape(v)}" for k, v in params]
        body += "<br><br>\n" + "<br>\n".join(param_lines)
    return body


def run_cgi() -> None:
    body = build_cgi_body(dict(os.environ))
    print("Content-Type: text/html; charset=utf-8")
    print()
    print(body)


class LocalCgiHandler(BaseHTTPRequestHandler):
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
            env_key = "HTTP_" + header.upper().replace("-", "_")
            env[env_key] = value
        env["REQUEST_METHOD"] = self.command
        env["QUERY_STRING"] = query
        env["REQUEST_URI"] = self.path

        body = build_cgi_body(env).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run_local_server(host: str = "127.0.0.1", port: int = 80) -> None:
    try:
        server = HTTPServer((host, port), LocalCgiHandler)
    except OSError:
        port = 8000
        server = HTTPServer((host, port), LocalCgiHandler)

    base = "http://cgi231.loc" if port == 80 else f"http://{host}:{port}"
    print(f"Server running at {base}/")
    print(f"Test query:       {base}/?x=10")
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
