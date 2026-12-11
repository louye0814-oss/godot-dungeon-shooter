#!/usr/bin/env python
"""本地 HTTP 服务器：在浏览器运行 Godot Web 构建。

用法: python scripts/serve.py [端口]   (默认 8000)
访问: http://localhost:8000

设置了 Godot Web 所需的跨域隔离响应头（COOP/COEP）。
"""
import http.server
import os
import socketserver
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "web"))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIR, **kwargs)

    def end_headers(self):
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        sys.stderr.write("[serve] %s - %s\n" % (self.address_string(), fmt % args))


class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


if not os.path.isfile(os.path.join(DIR, "index.html")):
    print(f"[serve] 未找到构建产物: {DIR}/index.html", file=sys.stderr)
    print("请先导出: godot --headless --export-release Web build/web/index.html", file=sys.stderr)
    sys.exit(1)

print(f"Serving {DIR} at http://localhost:{PORT}  (Ctrl+C 停止)")
with ThreadingHTTPServer(("", PORT), Handler) as httpd:
    httpd.serve_forever()
