# -*- coding: utf-8 -*-
"""手机上像 App 一样用：启动带口令的本地服务 + 生成一个公网 HTTPS 网址。

用法：双击 其他功能.bat → 选 12（或直接运行 python 工具/tunnel.py）
过程：
  1. 确保 cloudflared.exe 存在（首次自动从镜像下载，约 52MB）
  2. 以「需要口令」模式启动本地网站（127.0.0.1:8787）
  3. 建立 Cloudflare 快速隧道，得到一个 https://xxx.trycloudflare.com 网址
  4. 打印带口令的完整网址 → 手机浏览器打开 → 添加到主屏幕
关闭窗口即停止（网站和隧道都会停）。
"""
import os
import re
import socket
import subprocess
import sys
import time
import urllib.request

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BIN_DIR = os.path.join(HERE, 'bin')
CF = os.path.join(BIN_DIR, 'cloudflared.exe')
LOG = os.path.join(HERE, 'tunnel.log')
TOKEN_FILE = os.path.join(HERE, 'access_token.txt')
URL_FILE = os.path.join(HERE, 'tunnel_url.txt')

MIRRORS = [
    'https://gh-proxy.com/https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe',
    'https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe',
]
PORT = 8787


def port_open(port):
    s = socket.socket()
    s.settimeout(0.6)
    try:
        s.connect(('127.0.0.1', port))
        return True
    except Exception:
        return False
    finally:
        s.close()


def download_cloudflared():
    os.makedirs(BIN_DIR, exist_ok=True)
    for url in MIRRORS:
        print('下载 cloudflared（首次需要，约 52MB）…')
        print('  来源:', url.split('/')[2])
        tmp = CF + '.part'
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=60) as r, open(tmp, 'wb') as f:
                total = int(r.headers.get('Content-Length') or 0)
                got = 0
                last = 0
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
                    got += len(chunk)
                    if total and got - last > total * 0.15:
                        last = got
                        print('  已下载 %.0f%%' % (got * 100.0 / total))
            if got > 10 * 1024 * 1024:
                os.replace(tmp, CF)
                print('cloudflared 就绪：', CF)
                return True
        except Exception as e:
            print('  失败：', str(e)[:80])
            try:
                os.remove(tmp)
            except Exception:
                pass
    return False


def wait_token(timeout=20):
    for _ in range(int(timeout * 5)):
        if os.path.exists(TOKEN_FILE):
            t = open(TOKEN_FILE, encoding='utf-8').read().strip()
            if t:
                return t
        time.sleep(0.2)
    return ''


def start_cloudflared(port):
    """用 cloudflared 快速隧道（比 ssh 稳定），返回 (进程, 日志路径)"""
    log_path = os.path.join(HERE, 'tunnel.log')
    log = open(log_path, 'w', encoding='utf-8', errors='replace')
    proc = subprocess.Popen([CF, 'tunnel', '--url', 'http://127.0.0.1:%d' % port, '--no-autoupdate'],
                            cwd=ROOT, stdout=log, stderr=log)
    return proc, log_path


def wait_cloudflare_url(log_path, timeout=90):
    for _ in range(timeout * 2):
        time.sleep(0.5)
        try:
            txt = open(log_path, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        m = re.search(r'https://[a-z0-9-]+\.trycloudflare\.com', txt)
        if m:
            return m.group(0)
    return ''


def start_ssh_tunnel(port):
    """用 Windows 自带 ssh 连 localhost.run，返回 (进程, 日志路径)"""
    ssh = 'ssh'
    log_path = os.path.join(HERE, 'ssh_tunnel.log')
    log = open(log_path, 'w', encoding='utf-8', errors='replace')
    cmd = [
        ssh,
        '-o', 'StrictHostKeyChecking=no',
        '-o', 'UserKnownHostsFile=NUL',
        '-o', 'ServerAliveInterval=30',
        '-o', 'ExitOnForwardFailure=yes',
        '-R', '80:127.0.0.1:%d' % port,
        'nokey@localhost.run',
    ]
    proc = subprocess.Popen(cmd, cwd=ROOT, stdout=log, stderr=log)
    return proc, log_path


def wait_url(log_path, timeout=60):
    for _ in range(timeout * 2):
        time.sleep(0.5)
        try:
            txt = open(log_path, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        m = re.findall(r'https://[a-z0-9-]+\.(?:lhr\.life|localhost\.run)', txt)
        if m:
            return m[-1]
    return ''


def main():
    if not port_open(PORT):
        print('启动本地网站（带访问口令）…')
        server = subprocess.Popen([sys.executable, os.path.join(ROOT, 'server.py'), '--secure'],
                                  cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(60):
            if port_open(PORT):
                break
            time.sleep(0.25)
        if not port_open(PORT):
            print('本地服务启动失败。')
            return
    else:
        server = None
        print('检测到本地服务已在运行。')

    token = wait_token(10)
    if not token:
        print('读取访问口令失败（工具/access_token.txt）。')
        return

    if os.path.exists(CF):
        print('建立公网隧道…（cloudflared，10-30 秒）')
        proc, log_path = start_cloudflared(PORT)
        url = wait_cloudflare_url(log_path, 90)
    else:
        print('建立公网隧道…（ssh 直连，10 秒左右）')
        proc, log_path = start_ssh_tunnel(PORT)
        url = wait_url(log_path, 60)
    if not url:
        print('没能建立隧道。日志：', log_path)
        try:
            print(open(log_path, encoding='utf-8', errors='replace').read()[-600:])
        except Exception:
            pass
        proc.terminate()
        return

    full = url + '/index.html?k=' + token
    open(URL_FILE, 'w', encoding='utf-8').write(full)
    print('\n' + '=' * 62)
    print(' 手机访问网址（复制到手机浏览器）：')
    print(' ' + full)
    print('=' * 62)
    print(' 第一次带 ?k= 口令打开，之后会记住；建议“添加到主屏幕”当 App 用。')
    print(' 这个窗口要一直开着；关闭窗口 = 网站和隧道都停止。')
    print('=' * 62)
    try:
        while True:
            time.sleep(1)
            if proc.poll() is not None:
                print('\n隧道断开了（免费隧道会不定期重启），请重新运行。')
                break
    except KeyboardInterrupt:
        pass
    finally:
        try:
            proc.terminate()
        except Exception:
            pass
        if server:
            try:
                server.terminate()
            except Exception:
                pass


if __name__ == '__main__':
    main()
