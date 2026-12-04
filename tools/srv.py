# 大きな HTML(5MB 級のビューア)を安定して配る、スレッド版の簡易サーバー。普通の http.server は接続が切れやすい。
#   python srv.py <配るフォルダ> [ポート=8798]     例: python srv.py . 8798  →  http://127.0.0.1:8798/skinviewer_xxx.html
import http.server, os, socketserver, sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8798


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def log_message(self, *a):
        pass

    def copyfile(self, src, dst):
        try:
            while True:
                b = src.read(262144)
                if not b:
                    break
                dst.write(b)
        except Exception:
            pass


class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    request_queue_size = 64

    def handle_error(self, *a):
        pass


S(('127.0.0.1', PORT), H).serve_forever()
