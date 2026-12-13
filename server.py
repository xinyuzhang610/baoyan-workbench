#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
保研工作台 · 本地服务
- 提供网页访问（比 file:// 更稳，能正常 fetch 数据）
- 提供 /api/open 打开对应院校文件夹
- 提供 /api/upload 把材料直接上传到该学校的工作区
- 提供 /api/list 列出已上传文件

用法：双击「启动网站.bat」，或命令行 python 启动本地服务.py
仅监听 127.0.0.1，不对外网开放。
"""
import http.server
import json
import os
import re
import posixpath
import socketserver
import sys
import urllib.parse
import webbrowser

ROOT = os.path.dirname(os.path.abspath(__file__))
HOST = '127.0.0.1'
PORT = 8787

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

# ---- 访问口令（公网访问时启用；本地使用不启用）----
ACCESS_TOKEN_FILE = os.path.join(ROOT, '工具', 'access_token.txt')
ENFORCE = False
TOKEN = ''


def load_token():
    try:
        return open(ACCESS_TOKEN_FILE, encoding='utf-8').read().strip()
    except Exception:
        return ''


def ensure_token():
    t = load_token()
    if t:
        return t
    import secrets
    t = secrets.token_urlsafe(18)
    os.makedirs(os.path.dirname(ACCESS_TOKEN_FILE), exist_ok=True)
    open(ACCESS_TOKEN_FILE, 'w', encoding='utf-8').write(t)
    return t


MIME = {
    '.html': 'text/html; charset=utf-8',
    '.htm': 'text/html; charset=utf-8',
    '.js': 'application/javascript; charset=utf-8',
    '.css': 'text/css; charset=utf-8',
    '.json': 'application/json; charset=utf-8',
    '.svg': 'image/svg+xml',
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.webp': 'image/webp',
    '.pdf': 'application/pdf',
    '.ico': 'image/x-icon',
    '.txt': 'text/plain; charset=utf-8',
    '.md': 'text/plain; charset=utf-8',
    '.doc': 'application/msword',
    '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    '.xls': 'application/vnd.ms-excel',
    '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    '.ppt': 'application/vnd.ms-powerpoint',
    '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
    '.zip': 'application/zip',
}


def safe_path(rel):
    """把前端传来的相对路径限制在 ROOT 之内，防目录穿越。"""
    rel = (rel or '').replace('\\', '/').strip('/')
    rel = urllib.parse.unquote(rel)
    p = os.path.normpath(os.path.join(ROOT, rel))
    if not p.startswith(ROOT):
        raise ValueError('path escapes root: ' + rel)
    return p


def safe_filename(name):
    name = urllib.parse.unquote(name or '')
    name = os.path.basename(name.replace('\\', '/'))
    if not name or name in ('.', '..'):
        raise ValueError('bad filename')
    for ch in '<>:"|?*':
        name = name.replace(ch, '_')
    return name


def json_resp(handler, obj, code=200):
    body = json.dumps(obj, ensure_ascii=False).encode('utf-8')
    handler.send_response(code)
    handler.send_header('Content-Type', 'application/json; charset=utf-8')
    handler.send_header('Content-Length', str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    _set_cookie = False

    def end_headers(self):
        if self._set_cookie:
            self._set_cookie = False
            self.send_header('Set-Cookie', 'byk=%s; Path=/; Max-Age=31536000; HttpOnly; SameSite=Lax' % TOKEN)
        super().end_headers()

    def check_auth(self):
        if not ENFORCE:
            return True
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)
        k = (qs.get('k') or [''])[0]
        if k and k == TOKEN:
            self._set_cookie = True
            return True
        cookie = self.headers.get('Cookie') or ''
        m = re.search(r'(?:^|;\s*)byk=([^;]+)', cookie)
        if m and m.group(1) == TOKEN:
            return True
        data = ('<meta charset="utf-8"><div style="font:16px/1.7 -apple-system,sans-serif;padding:40px;text-align:center">'
                '<h3>需要访问口令</h3><p>这个网址只给本人使用，请用带口令的链接打开。</p></div>').encode('utf-8')
        self.send_response(403)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)
        return False

    def log_message(self, fmt, *args):
        sys.stdout.write('[%s] %s\n' % (self.log_date_time_string(), fmt % args))

    # ---------- API ----------
    def do_POST(self):
        if not self.check_auth():
            return
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == '/api/open':
            return self.api_open(parsed)
        if parsed.path == '/api/upload':
            return self.api_upload(parsed)
        return json_resp(self, {'ok': False, 'error': 'not found'}, 404)

    def do_GET(self):
        if not self.check_auth():
            return
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == '/api/ping':
            return json_resp(self, {'ok': True, 'root': ROOT})
        if parsed.path == '/api/list':
            return self.api_list(parsed)
        return super().do_GET()

    def api_open(self, parsed):
        qs = urllib.parse.parse_qs(parsed.query)
        try:
            p = safe_path(qs.get('path', [''])[0])
        except ValueError as e:
            return json_resp(self, {'ok': False, 'error': str(e)}, 400)
        if not os.path.isdir(p):
            return json_resp(self, {'ok': False, 'error': '目录不存在: ' + p}, 404)
        try:
            os.startfile(p)  # Windows
            return json_resp(self, {'ok': True, 'path': p})
        except Exception as e:
            return json_resp(self, {'ok': False, 'error': str(e)}, 500)

    def api_list(self, parsed):
        qs = urllib.parse.parse_qs(parsed.query)
        try:
            p = safe_path(qs.get('path', [''])[0])
        except ValueError as e:
            return json_resp(self, {'ok': False, 'error': str(e)}, 400)
        out = []
        if os.path.isdir(p):
            for name in sorted(os.listdir(p)):
                fp = os.path.join(p, name)
                if os.path.isfile(fp):
                    st = os.stat(fp)
                    out.append({'name': name, 'size': st.st_size})
        return json_resp(self, out)

    def api_upload(self, parsed):
        qs = urllib.parse.parse_qs(parsed.query)
        try:
            d = safe_path(qs.get('path', [''])[0])
            name = safe_filename(qs.get('name', [''])[0])
        except ValueError as e:
            return json_resp(self, {'ok': False, 'error': str(e)}, 400)
        if not os.path.isdir(d):
            return json_resp(self, {'ok': False, 'error': '目标目录不存在'}, 404)
        length = int(self.headers.get('Content-Length') or 0)
        if length <= 0:
            return json_resp(self, {'ok': False, 'error': '空文件'}, 400)
        target = os.path.join(d, name)
        with open(target, 'wb') as f:
            remaining = length
            while remaining > 0:
                chunk = self.rfile.read(min(remaining, 1 << 20))
                if not chunk:
                    break
                f.write(chunk)
                remaining -= len(chunk)
        return json_resp(self, {'ok': True, 'path': target, 'size': length})


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def lan_ip():
    """取本机局域网 IP（手机同 WiFi 访问用）"""
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return '127.0.0.1'


def main():
    global HOST
    os.chdir(ROOT)
    global ENFORCE, TOKEN
    if '--lan' in sys.argv:
        HOST = '0.0.0.0'
    if '--secure' in sys.argv:
        ENFORCE = True
        TOKEN = ensure_token()
    url = 'http://%s:%d/' % ('127.0.0.1', PORT)
    try:
        httpd = Server((HOST, PORT), Handler)
    except OSError:
        print('端口 %d 被占用。可能服务已经在运行，直接打开 %s' % (PORT, url))
        webbrowser.open(url)
        return
    print('=' * 58)
    print(' 保研工作台 已启动')
    print(' 本机网址：' + url)
    if ENFORCE:
        print(' 访问口令已启用（token 存在 工具/access_token.txt）')
    if HOST == '0.0.0.0':
        print(' 手机访问：http://%s:%d/   （手机连同一个 WiFi 打开）' % (lan_ip(), PORT))
    else:
        print(' 想用手机访问：关闭本窗口，改双击「启动网站_手机可访问.bat」')
    print(' 目录：' + ROOT)
    print(' 关闭这个窗口即停止服务（Ctrl+C）')
    print('=' * 58)
    try:
        webbrowser.open(url)
    except Exception:
        pass
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print('\n已停止。')


if __name__ == '__main__':
    main()
