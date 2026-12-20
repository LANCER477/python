import json
import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit

CGI_DIR = os.path.dirname(os.path.abspath(__file__))


class CgiBridgeHandler(BaseHTTPRequestHandler):
    def _handle(self) -> None:
        parsed = urlsplit(self.path)
        query = "access-token=123"
        if parsed.query:
            query += "&" + parsed.query

        env = os.environ.copy()
        raw_headers: list[list[str]] = []
        for header, value in self.headers.items():
            raw_headers.append([header, value])
            env_key = "HTTP_" + header.upper().replace("-", "_")
            if env_key in env:
                env[env_key] += ", " + value
            else:
                env[env_key] = value
        env["RAW_HEADERS_JSON"] = json.dumps(raw_headers)
        env["REQUEST_METHOD"] = self.command
        env["REQUEST_URI"] = self.path
        env["QUERY_STRING"] = query

        content_length = int(self.headers.get("Content-Length", "0") or "0")
        req_body = self.rfile.read(content_length) if content_length > 0 else b""

        res = subprocess.run(
            [sys.executable, "access_manager.py"],
            cwd=CGI_DIR,
            env=env,
            input=req_body,
            capture_output=True,
        )

        raw = res.stdout
        sep = b"\r\n\r\n" if b"\r\n\r\n" in raw else b"\n\n"
        if sep in raw:
            head_bytes, body = raw.split(sep, 1)
            status = 200
            headers: list[tuple[str, str]] = []
            for line in head_bytes.decode("utf-8", "replace").splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    k_strip, v_strip = k.strip(), v.strip()
                    if k_strip.lower() == "status":
                        status = int(v_strip.split()[0])
                    else:
                        headers.append((k_strip, v_strip))
            self.send_response(status)
            for k, v in headers:
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            err = res.stderr or raw or b"CGI Error"
            self.send_response(500)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(err)))
            self.end_headers()
            self.wfile.write(err)

    def do_GET(self) -> None:
        self._handle()

    def do_POST(self) -> None:
        self._handle()

    def do_PUT(self) -> None:
        self._handle()

    def do_PATCH(self) -> None:
        self._handle()

    def do_DELETE(self) -> None:
        self._handle()


def main() -> None:
    port = 80
    try:
        server = HTTPServer(("127.0.0.1", port), CgiBridgeHandler)
    except OSError:
        port = 8000
        server = HTTPServer(("127.0.0.1", port), CgiBridgeHandler)

    base = "http://cgi231.loc" if port == 80 else f"http://127.0.0.1:{port}"
    print(f"2_CGI server running at {base}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
