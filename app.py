# -*- coding: utf-8 -*-
"""問答蛇梯王 後端：只用 Python 標準函式庫，不需 pip install。
執行：python app.py   然後開瀏覽器到 http://127.0.0.1:8000
"""
import json
import os
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from game import Game, MAX_PLAYERS, MIN_PLAYERS

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
THREE = os.path.join(ROOT, "three.min.js")
THREE_URL = "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"
GAMES, LOCK = {}, threading.Lock()


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body, ctype="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path.split("?")[0] in ("/", "/index.html"):
            with open(os.path.join(ROOT, "index.html"), "rb") as f:
                return self.reply(200, f.read(), "text/html; charset=utf-8")
        if self.path.split("?")[0] == "/static/three.min.js" and os.path.exists(THREE):
            with open(THREE, "rb") as f:
                return self.reply(200, f.read(), "application/javascript")
        self.reply(404, {"error": "not found"})

    def do_POST(self):
        try:
            size = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(size) or b"{}")
            with LOCK:
                if self.path == "/api/new":
                    names = [str(s).strip()[:12] or f"玩家{i}" for i, s in enumerate(data.get("names", []), 1)]
                    if not MIN_PLAYERS <= len(names) <= MAX_PLAYERS:
                        raise ValueError(f"玩家人數須為 {MIN_PLAYERS}~{MAX_PLAYERS} 人")
                    g = Game(names)
                    GAMES[g.id] = g
                    while len(GAMES) > 200:              # 避免記憶體無限成長
                        GAMES.pop(next(iter(GAMES)))
                    return self.reply(200, g.public())
                if self.path == "/api/act":
                    g = GAMES.get(data.get("id"))
                    if not g:
                        raise ValueError("找不到這局遊戲，請重新開始")
                    return self.reply(200, g.act(data.get("action"), data.get("value")))
            self.reply(404, {"error": "not found"})
        except (ValueError, json.JSONDecodeError) as e:
            self.reply(400, {"error": str(e)})


if __name__ == "__main__":
    if not os.path.exists(THREE):                    # 第一次執行時下載 three.js，之後可離線使用
        try:
            with urllib.request.urlopen(THREE_URL, timeout=15) as r, open(THREE, "wb") as f:
                f.write(r.read())
        except Exception:
            print("（無法下載 three.js，網頁將改由 CDN 載入，需要網路）")
    host, port = os.environ.get("HOST", "127.0.0.1"), int(os.environ.get("PORT", 8000))
    print(f"🎲 問答蛇梯王已啟動：http://{host}:{port}  （Ctrl+C 結束）")
    ThreadingHTTPServer((host, port), Handler).serve_forever()
