# ブラウザ(ビューア)が canvas.toDataURL を POST してくる画像を、renders\ に保存する小さな受け口。
#   python recv.py <保存先フォルダ> [ポート=8794]     例: python recv.py renders 8794
# ブラウザ側: fetch('http://127.0.0.1:8794/<名前>.png', {method:'POST', body: canvas.toDataURL('image/png')})
import base64, http.server, os, sys

OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'renders')
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8794


class H(http.server.BaseHTTPRequestHandler):
    def _c(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', '*')

    def do_OPTIONS(self):
        self.send_response(204); self._c(); self.end_headers()

    def do_POST(self):
        name = os.path.basename(self.path.strip('/'))
        n = int(self.headers['Content-Length'])
        d = self.rfile.read(n).decode().split(',', 1)[-1]
        open(os.path.join(OUT, name), 'wb').write(base64.b64decode(d))
        self.send_response(200); self._c(); self.end_headers(); self.wfile.write(b'ok')

    def log_message(self, *a):
        pass


http.server.HTTPServer(('127.0.0.1', PORT), H).serve_forever()
