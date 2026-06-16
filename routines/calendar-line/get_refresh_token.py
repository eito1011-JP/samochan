#!/usr/bin/env python3
"""Google カレンダー読み取り用のリフレッシュトークンを 1 回だけ取得する補助スクリプト。

事前に Google Cloud で「OAuth クライアント ID」を作っておく（種類は「デスクトップ」）。
そのときの client_id / client_secret を環境変数で渡して実行する:

  GOOGLE_CLIENT_ID=xxxx GOOGLE_CLIENT_SECRET=yyyy python3 get_refresh_token.py

ブラウザが開いて同意すると、リフレッシュトークンが表示される。
それを notify.py の GOOGLE_REFRESH_TOKEN として使う。
"""

import os
import sys
import urllib.parse
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

SCOPE = "https://www.googleapis.com/auth/calendar.readonly"
REDIRECT_HOST = "localhost"
REDIRECT_PORT = 8765
REDIRECT_URI = f"http://{REDIRECT_HOST}:{REDIRECT_PORT}/"

_auth_code = {}


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        params = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        _auth_code["code"] = params.get("code", [None])[0]
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write("認証できました。このタブは閉じて大丈夫です。".encode())

    def log_message(self, *args):
        pass  # アクセスログは出さない


def main():
    client_id = os.environ.get("GOOGLE_CLIENT_ID")
    client_secret = os.environ.get("GOOGLE_CLIENT_SECRET")
    if not client_id or not client_secret:
        sys.exit("GOOGLE_CLIENT_ID と GOOGLE_CLIENT_SECRET を環境変数で渡してください")

    auth_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": client_id,
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": SCOPE,
        "access_type": "offline",   # リフレッシュトークンをもらうために必須
        "prompt": "consent",        # 毎回リフレッシュトークンを返させる
    })

    print("ブラウザで同意画面を開きます。開かなければ以下の URL を手で開いてください:\n")
    print(auth_url + "\n")
    webbrowser.open(auth_url)

    server = HTTPServer((REDIRECT_HOST, REDIRECT_PORT), _Handler)
    server.handle_request()  # 1 回だけ受ける
    code = _auth_code.get("code")
    if not code:
        sys.exit("認証コードを受け取れませんでした")

    body = urllib.parse.urlencode({
        "code": code,
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": REDIRECT_URI,
        "grant_type": "authorization_code",
    }).encode()
    req = urllib.request.Request(
        "https://oauth2.googleapis.com/token", data=body, method="POST"
    )
    import json
    with urllib.request.urlopen(req) as res:
        tokens = json.load(res)

    refresh_token = tokens.get("refresh_token")
    if not refresh_token:
        sys.exit(f"リフレッシュトークンが返りませんでした: {tokens}")

    print("\n=== これを GOOGLE_REFRESH_TOKEN として保存してください ===")
    print(refresh_token)


if __name__ == "__main__":
    main()
