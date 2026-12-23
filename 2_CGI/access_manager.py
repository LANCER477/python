#!C:/Users/maksi/anaconda3/python.exe
# Диспетчер доступу (Access Manager)
# редагування конфігурації серверу, для Apache це окремий
# файл .htaccess
# Але повна переадресація на ДД робить це у т.ч. і для
# статичних ресурсів: зображень, JS, CSS файлів тощо.
#
import sys, io

# sys.stdout = codecs.getwriter('utf8')(sys.stdout.detach())
# sys.stdin  = codecs.getreader('utf8')(sys.stdin.detach())
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, "utf-8")
sys.stdin  = io.TextIOWrapper(sys.stdin.buffer, "utf-8")

# Передача параметрів
# В режимі CGI дані про запит збираються в оточенні запуска скрипта
# (environment): os.environ у форматі ключ:значення
# При цьому передається багато чутливої інформації.
# З метою її убезпечення лишаємо у програмі тільки необхідні дані
import os
from urllib.parse import parse_qsl


def quit() :
    sys.stdout.flush()  # Передаємо буфер обміну
    os._exit(0)         # Примусово зупиняємо скрипт

env = {
    k: v for k, v in os.environ.items()
    if k.startswith("HTTP_") or k in ("REQUEST_METHOD", "QUERY_STRING", "REQUEST_URI")
}

query_string = env.get("QUERY_STRING", "")
qp: dict[str, str | list[str]] = {}
for k, v in parse_qsl(query_string, keep_blank_values=True):
    if k in qp:
        existing = qp[k]
        if isinstance(existing, list):
            existing.append(v)
        else:
            qp[k] = [existing, v]
    else:
        qp[k] = v

request_uri = env.get("REQUEST_URI", "/")
MAX_URI_LEN = 160
if len(request_uri) > MAX_URI_LEN:
    sys.stdout.buffer.write(b"Status: 414 URI Too Long\r\nContent-Type: text/plain; charset=utf-8\r\n\r\n")
    sys.stdout.buffer.write(
        f"414 URI Too Long: {len(request_uri)} symbols got, max {MAX_URI_LEN}".encode("utf-8")
    )
    quit()

path = request_uri.split("?", 1)[0]

if ".." in path:
    sys.stdout.buffer.write(b"Status: 403 Forbidden\r\nContent-Type: text/plain\r\n\r\nForbidden")
    quit()

# формуємо тип контенту + обмежуємо формати файлів
media_types = {
    '.png' : 'image/png',
    '.jpg' : 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.js'  : 'text/javascript',
    '.css' : 'text/css',
    '.html': 'text/html',
}
ext = path[path.rindex('.'):] if '.' in path else ''
if ext in media_types :
    # перевірка наявності файлу - спроба його відкриття
    try:
        with open(f"./static{path}", "rb") as file :
            sys.stdout.buffer.write(f"Content-Type: {media_types[ext]}\r\n\r\n".encode())
            sys.stdout.buffer.write(file.read())
    except:
        pass
    else:
        quit()
# -- кінець роботи зі статичними файлами
# Внутрішня маршрутизація
import importlib
import json
from cgi_error import CgiError
from models.rest.rest_response import RestResponse

raw_parts = path.lstrip("/").split("/", 2)
path_parts = raw_parts if raw_parts != [""] else []
controller_name = path_parts[0] if len(path_parts) > 0 and path_parts[0] else "home"
path_action = path_parts[1] if len(path_parts) > 1 and path_parts[1] else None
action_name = path_action if path_action else "index"
path_id = path_parts[2] if len(path_parts) > 2 and path_parts[2] else None
method = env.get("REQUEST_METHOD", "GET")

headers: dict[str, str | list[str]] = {}
raw_headers_json = os.environ.get("RAW_HEADERS_JSON")
if raw_headers_json:
    for h_key, h_val in json.loads(raw_headers_json):
        h_name = "-".join(part.capitalize() for part in h_key.replace("_", "-").split("-") if part)
        if h_name in headers:
            existing_h = headers[h_name]
            if isinstance(existing_h, list):
                existing_h.append(h_val)
            else:
                headers[h_name] = [existing_h, h_val]
        else:
            headers[h_name] = h_val
else:
    for k, v in env.items():
        if not k.startswith("HTTP_"):
            continue
        h_name = "-".join(part.capitalize() for part in k[5:].split("_"))
        if ", " in v and h_name not in ("Accept", "Accept-Encoding", "Accept-Language", "User-Agent"):
            headers[h_name] = [part.strip() for part in v.split(", ")]
        else:
            headers[h_name] = v
query_params = {k: v for k, v in qp.items() if k != "access-token"}
body = None
if method in ("POST", "PUT", "PATCH"):
    raw_bytes = sys.stdin.buffer.read()
    raw_body = raw_bytes.decode("utf-8", errors="replace")
    if raw_body:
        content_type = headers.get("Content-Type", "")
        if isinstance(content_type, list):
            content_type = content_type[0]
        if "application/json" in content_type.lower():
            try:
                body = json.loads(raw_body)
            except json.JSONDecodeError:
                body = raw_body
        else:
            body = raw_body

request = {
    "headers": headers,
    "path": path,
    "path_parts": path_parts,
    "query_params": query_params,
    "path_action": path_action,
    "path_id": path_id,
    "method": method,
    "body": body,
}

try:
    module = importlib.import_module(f"controllers.{controller_name}_controller")
    controller_class = getattr(module, f"{controller_name.capitalize()}Controller")
    controller = controller_class(request)
    serve_handler = getattr(controller, "serve", None)
    if path_action is None and callable(serve_handler):
        result = serve_handler()
    else:
        action = getattr(controller, action_name)
        result = action()
except CgiError as err:
    sys.stdout.buffer.write(
        f"Status: {err.code} {err.phrase}\r\nContent-Type: text/plain; charset=utf-8\r\n\r\n".encode("utf-8")
    )
    sys.stdout.buffer.write(str(err).encode("utf-8"))
except Exception:
    sys.stdout.buffer.write(b"Content-Type: text/html; charset=utf-8\r\n\r\n")
    with open("./views/am.html", "rb") as file :
        sys.stdout.buffer.write(file.read())
else:
    if isinstance(result, RestResponse):
        sys.stdout.buffer.write(b"Content-Type: application/json; charset=utf-8\r\n\r\n")
        payload = json.dumps(
            result,
            default=lambda x: x.__json__() if hasattr(x, "__json__") else (x.to_json() if hasattr(x, "to_json") else str(x)),
            ensure_ascii=False,
            indent=4,
        )
        sys.stdout.buffer.write(payload.encode("utf-8"))
    elif isinstance(result, (dict, list)):
        sys.stdout.buffer.write(b"Content-Type: application/json; charset=utf-8\r\n\r\n")
        sys.stdout.buffer.write(json.dumps(result, ensure_ascii=False, indent=4).encode("utf-8"))
    else:
        sys.stdout.buffer.write(b"Content-Type: text/html; charset=utf-8\r\n\r\n")
        sys.stdout.buffer.write(str(result).encode("utf-8"))

# print(env, '<br/>', qp, "<hr/>", path, ext)
