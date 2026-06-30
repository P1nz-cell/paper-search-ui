"""
论文查询助手 - 后端代理服务 (Python 版)

作用：代理前端请求到 Dify API，解决跨域问题，保护 API Key 安全

使用方法：
   1. 修改下方 DIFY_API_KEY 和 DIFY_BASE_URL
   2. 运行: python server.py
   3. 访问: http://localhost:3456
"""

import http.server
import json
import urllib.request
import urllib.error
import os
import sys
import ssl
from urllib.parse import urlparse, urljoin

# ==================== 配置 ====================
# 从环境变量读取，未设置则使用默认值
DIFY_API_KEY = os.environ.get('DIFY_API_KEY', 'app-xxxxxxxxxxxxxxxx')
DIFY_BASE_URL = os.environ.get('DIFY_BASE_URL', 'https://cloud.dify.ai')
DIFY_API_PATH = '/v1/workflows/run'      # 工作流执行接口

PORT = int(os.environ.get('PORT', 3456))

# ==================== MIME 类型 ====================
MIME_TYPES = {
    '.html': 'text/html; charset=utf-8',
    '.css': 'text/css; charset=utf-8',
    '.js': 'application/javascript; charset=utf-8',
    '.json': 'application/json; charset=utf-8',
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.svg': 'image/svg+xml',
    '.ico': 'image/x-icon',
    '.gif': 'image/gif',
}


def log(msg):
    """打印带时间戳的日志"""
    from datetime import datetime
    ts = datetime.now().strftime('%H:%M:%S')
    print(f'[{ts}] {msg}')


def proxy_to_dify(payload):
    """将请求代理转发到 Dify API"""
    dify_url = urljoin(DIFY_BASE_URL.rstrip('/'), DIFY_API_PATH.lstrip('/'))

    data = json.dumps(payload).encode('utf-8')

    req = urllib.request.Request(
        dify_url,
        data=data,
        headers={
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {DIFY_API_KEY}',
        },
        method='POST'
    )

    # 忽略 SSL 证书验证（如果使用自签名证书）
    ctx = ssl.create_default_context()

    try:
        with urllib.request.urlopen(req, context=ctx, timeout=120) as resp:
            body = resp.read().decode('utf-8')
            return resp.status, body
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8') if e.fp else '{}'
        return e.code, body
    except urllib.error.URLError as e:
        return 502, json.dumps({
            'data': {
                'status': 'failed',
                'error': f'无法连接到 Dify: {str(e.reason)}。请检查 DIFY_BASE_URL 配置和网络连接。'
            }
        })
    except Exception as e:
        return 500, json.dumps({
            'data': {
                'status': 'failed',
                'error': f'代理请求异常: {str(e)}'
            }
        })


class ProxyHandler(http.server.SimpleHTTPRequestHandler):
    """自定义 HTTP 请求处理器"""

    def __init__(self, *args, **kwargs):
        # 设置静态文件根目录为当前脚本所在目录
        super().__init__(*args, directory=os.path.dirname(os.path.abspath(__file__)), **kwargs)

    def log_message(self, format, *args):
        """自定义日志格式"""
        log(f'{self.address_string()} - {format % args}')

    def do_OPTIONS(self):
        """处理 CORS 预检请求"""
        self.send_cors_headers()
        self.send_response(204)
        self.end_headers()

    def send_cors_headers(self):
        """发送 CORS 响应头"""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')

    def do_POST(self):
        """处理 POST 请求"""
        parsed = urlparse(self.path)

        if parsed.path == '/api/proxy':
            return self.handle_proxy()

        # 其他 POST 请求返回 404
        self.send_response(404)
        self.end_headers()
        self.wfile.write(b'{"error":"Not Found"}')

    def handle_proxy(self):
        """处理 /api/proxy 代理请求"""
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8')

        try:
            payload = json.loads(body)
            keyword = payload.get('inputs', {}).get('keyword', '(未提供)')
            log(f'收到搜索请求 → 关键词: {keyword}')
        except json.JSONDecodeError:
            self.send_response(400)
            self.send_cors_headers()
            self.end_headers()
            self.wfile.write(json.dumps({'error': '无效的 JSON 请求体'}).encode())
            return

        status, response_body = proxy_to_dify(payload)
        log(f'Dify 响应 → 状态码: {status}')

        self.send_response(status)
        self.send_cors_headers()
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(response_body.encode('utf-8'))

    def do_GET(self):
        """处理 GET 请求"""
        parsed = urlparse(self.path)

        # 健康检查
        if parsed.path == '/api/health':
            self.send_response(200)
            self.send_cors_headers()
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            import time
            self.wfile.write(json.dumps({
                'status': 'ok',
                'timestamp': int(time.time() * 1000)
            }).encode())
            return

        # 默认：返回 index.html
        if parsed.path == '/':
            self.path = '/index.html'

        # 静态文件
        return super().do_GET()

    def end_headers(self):
        """在所有响应中添加 CORS 头"""
        self.send_cors_headers()
        super().end_headers()


def main():
    """启动服务"""
    print()
    print('  ╔══════════════════════════════════════════════╗')
    print('  ║     📚  论文查询助手 Web UI 已启动          ║')
    print('  ╠══════════════════════════════════════════════╣')
    print(f'  ║  访问地址:  http://localhost:{PORT}              ║')
    print(f'  ║  健康检查:  http://localhost:{PORT}/api/health        ║')
    print('  ╠══════════════════════════════════════════════╣')
    print('  ║  请确认 server.py 中的配置:                ║')
    print('  ║  - DIFY_API_KEY   (你的 API Key)            ║')
    print('  ║  - DIFY_BASE_URL  (Dify 平台地址)            ║')
    print('  ╚══════════════════════════════════════════════╝')
    print()

    server = http.server.HTTPServer(('0.0.0.0', PORT), ProxyHandler)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\n服务已停止')
        server.server_close()
        sys.exit(0)


if __name__ == '__main__':
    main()
