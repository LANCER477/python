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

env = {
    k: v for k, v in os.environ.items()
    if k.startswith("HTTP_") or k in ("REQUEST_METHOD", "QUERY_STRING", "REQUEST_URI")
}

query_string = env.get("QUERY_STRING", "")
qp = {}
for part in query_string.split("&"):
    if "=" in part:
        k, v = part.split("=", 1)
        qp[k] = v

request_uri = env.get("REQUEST_URI", "/")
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

raw_parts = path.lstrip("/").split("/", 2)
path_parts = raw_parts if raw_parts != [""] else []
controller_name = path_parts[0] if len(path_parts) > 0 and path_parts[0] else "home"
path_action = path_parts[1] if len(path_parts) > 1 and path_parts[1] else None
action_name = path_action if path_action else "index"
path_id = path_parts[2] if len(path_parts) > 2 and path_parts[2] else None
method = env.get("REQUEST_METHOD", "GET")

query_params = {k: v for k, v in qp.items() if k != "access-token"}
request = {
    "env": env,
    "path": path,
    "path_parts": path_parts,
    "query_params": query_params,
    "path_action": path_action,
    "path_id": path_id,
    "method": method,
}

try:
    module = importlib.import_module(f"controllers.{controller_name}_controller")
    controller_class = getattr(module, f"{controller_name.capitalize()}Controller")
    controller = controller_class(request)
    method_handler = getattr(controller, f"do_{method.lower()}", None)
    if path_action is None and callable(method_handler):
        result = method_handler()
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
    if isinstance(result, (dict, list)):
        sys.stdout.buffer.write(b"Content-Type: application/json; charset=utf-8\r\n\r\n")
        sys.stdout.buffer.write(json.dumps(result, ensure_ascii=False, indent=4).encode("utf-8"))
    else:
        sys.stdout.buffer.write(b"Content-Type: text/html; charset=utf-8\r\n\r\n")
        sys.stdout.buffer.write(str(result).encode("utf-8"))

# print(env, '<br/>', qp, "<hr/>", path, ext)
