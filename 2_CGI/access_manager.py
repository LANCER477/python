#!C:/Users/maksi/anaconda3/python.exe
import os
from urllib.parse import parse_qsl


def main():
    print("Content-Type: text/html; charset=utf-8")
    print()
    for key, value in os.environ.items():
        if key.startswith("HTTP_") or key in ("REQUEST_METHOD", "QUERY_STRING", "REQUEST_URI"):
            print(f"{key} = {value}<br>")
    print("<br>")
    for key, value in parse_qsl(os.environ.get("QUERY_STRING", ""), keep_blank_values=True):
        print(f"{key} = {value}<br>")


if __name__ == "__main__":
    main()
