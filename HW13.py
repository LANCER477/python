#!C:/Users/maksi/anaconda3/python.exe
import html
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


def format_header_name(env_key: str) -> str:
    return "-".join(part.capitalize() for part in env_key[5:].split("_"))


def build_headers_html(env: dict[str, str]) -> str:
    lines = []
    for key, value in env.items():
        if key.startswith("HTTP_"):
            header_name = format_header_name(key)
            lines.append(f"{html.escape(header_name)}: {html.escape(value)}")
    return "<br>\n".join(lines)


def run_cgi() -> None:
    body = build_headers_html(dict(os.environ))
    print("Content-Type: text/html; charset=utf-8")
    print()
    print(body)


class HeadersCgiHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return

        env: dict[str, str] = {}
        for header, value in self.headers.items():
            env_key = "HTTP_" + header.upper().replace("-", "_")
            env[env_key] = value

        body = build_headers_html(env).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run_local_server(host: str = "127.0.0.1", port: int = 80) -> None:
    try:
        server = HTTPServer((host, port), HeadersCgiHandler)
    except OSError:
        port = 8000
        server = HTTPServer((host, port), HeadersCgiHandler)

    base = "http://cgi231.loc" if port == 80 else f"http://{host}:{port}"
    print(f"Server running at {base}/")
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
