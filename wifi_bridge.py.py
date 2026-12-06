import base64
import json
import socket
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = 9100

class BridgeHandler(BaseHTTPRequestHandler):
    def _send_cors_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        # 允許 HTTPS 網頁 (GitHub Pages) 存取本機或區網 HTTP 服務 (Private Network Access)
        self.send_header('Access-Control-Allow-Private-Network', 'true')

    def do_OPTIONS(self):
        self.send_response(200)
        self._send_cors_headers()
        self.end_headers()

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        body = json.loads(self.rfile.read(content_length).decode('utf-8'))
        printer_ip = body.get('ip', '')
        printer_port = int(body.get('port', 9100))

        try:
            if self.path == '/ping':
                with socket.create_connection((printer_ip, printer_port), timeout=2):
                    pass
                res = {'success': True, 'message': '連線成功'}
            elif self.path == '/print':
                raw_bytes = base64.b64decode(body['dataBase64'])
                with socket.create_connection((printer_ip, printer_port), timeout=5) as s:
                    s.sendall(raw_bytes)
                res = {'success': True}
            else:
                res = {'success': False, 'message': '未知路徑'}
        except Exception as e:
            res = {'success': False, 'message': str(e)}

        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self._send_cors_headers()
        self.end_headers()
        self.wfile.write(json.dumps(res).encode('utf-8'))

if __name__ == '__main__':
    print(f"Brother QL-820NWB Wi-Fi 橋接器已啟動 (監聽埠 {PORT})...")
    print("請保持此視窗開啟，即可從網頁直接 Wi-Fi 列印貼紙！")
    HTTPServer(('0.0.0.0', PORT), BridgeHandler).serve_forever()