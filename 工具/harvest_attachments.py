# -*- coding: utf-8 -*-
"""
第二遍：读 data/school-docs.js 里已抓到的通知，进入每条通知详情页，
识别并下载附件（校验文件头，命名带正确扩展名），结果合并回 school-docs.js。
"""
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

# 安全地切到 UTF-8 输出：用 reconfigure（重复导入不会重复包装）
try:
    if (getattr(sys.stdout, 'encoding', '') or '').lower().replace('-', '') != 'utf8':
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if (getattr(sys.stderr, 'encoding', '') or '').lower().replace('-', '') != 'utf8':
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass
ROOT = r'D:\claude\6_保研\06_保研网站'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
DOCS_JS = os.path.join(ROOT, 'data', 'school-docs.js')

CT_EXT = [
    ('application/pdf', '.pdf'),
    ('application/msword', '.doc'),
    ('application/vnd.openxmlformats-officedocument.wordprocessingml', '.docx'),
    ('application/vnd.ms-excel', '.xls'),
    ('application/vnd.openxmlformats-officedocument.spreadsheetml', '.xlsx'),
    ('application/vnd.openxmlformats-officedocument.presentationml', '.pptx'),
    ('application/vnd.ms-powerpoint', '.ppt'),
    ('application/zip', '.zip'),
    ('application/x-7z-compressed', '.7z'),
    ('application/x-rar', '.rar'),
]
MAGIC = [
    (b'%PDF', '.pdf'),
    (b'PK\x03\x04', '.zip'),   # docx/xlsx/pptx 也是 zip
    (b'\xd0\xcf\x11\xe0', '.doc'),
    (b'Rar!', '.rar'),
    (b'7z\xbc\xaf', '.7z'),
]


def _ctx(insecure=False):
    import ssl
    c = ssl.create_default_context()
    if insecure:
        c.check_hostname = False
        c.verify_mode = ssl.CERT_NONE
        try:
            c.options |= ssl.OP_LEGACY_SERVER_CONNECT
        except Exception:
            pass
        try:
            c.set_ciphers('DEFAULT@SECLEVEL=1')
        except Exception:
            pass
    return c


def fetch(url, referer=None, timeout=20):
    h = {'User-Agent': UA, 'Accept': '*/*', 'Accept-Language': 'zh-CN,zh;q=0.9'}
    if referer:
        h['Referer'] = referer
    req = urllib.request.Request(url, headers=h)
    last = None
    for insecure in (False, True):
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=_ctx(insecure)) as r:
                return r.read(), dict(r.headers), r.geturl()
        except Exception as e:
            last = e
            continue
    raise last


def decode_html(raw, headers):
    ctype = headers.get('Content-Type', '') or ''
    chars = []
    m = re.search(r'charset=([\w-]+)', ctype, re.I)
    if m:
        chars.append(m.group(1))
    chars += ['utf-8', 'gb18030']
    for enc in chars:
        try:
            return raw.decode(enc)
        except Exception:
            continue
    return raw.decode('utf-8', errors='replace')


def clean_text(s):
    s = re.sub(r'<[^>]+>', '', s)
    s = s.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    return re.sub(r'\s+', ' ', s).strip()


EXT_RE = r'\.(?:docx?|xlsx?|pdf|zip|rar|7z|pptx?|txt)$'


def guess_ext_from_ct(ct, data):
    ct = (ct or '').lower()
    for key, ext in CT_EXT:
        if key in ct:
            return ext
    for magic, ext in MAGIC:
        if data.startswith(magic):
            if ext == '.zip':
                if data[4:8] in (b'word',):
                    return '.docx'
                if data[4:8] == b'xl/':
                    return '.xlsx'
                if data[4:8] == b'ppt/':
                    return '.pptx'
            return ext
    return None


def attach_links(html, base):
    out = []
    for m in re.finditer(r'<a\s([^>]*)>(.*?)</a>', html, re.S | re.I):
        attrs, inner = m.group(1), m.group(2)
        hm = re.search(r'href\s*=\s*["\']([^"\']+)["\']', attrs, re.I)
        if not hm:
            continue
        href = hm.group(1).strip()
        if href.startswith(('javascript:', '#', 'mailto:')):
            continue
        text = clean_text(inner)
        url = urllib.parse.urljoin(base, href)
        low = url.lower()
        looks_file = bool(re.search(r'\.(docx?|xlsx?|pdf|zip|rar|7z|pptx?)(\?|$)', low))
        looks_dl = bool(re.search(r'(download|downfile|attach|fujian|uploadfile)', low, re.I))
        text_is_file = bool(re.search(EXT_RE, text, re.I))
        if looks_file or looks_dl or text_is_file:
            # 排除导航类
            if any(k in text for k in ['首页', '返回', '更多', '登录']):
                continue
            out.append((text, url))
    # 去重
    seen, res = set(), []
    for t, u in out:
        if u in seen:
            continue
        seen.add(u)
        res.append((t, u))
    return res


def build_name(text, url, ct, data, idx, title):
    # 1) 文本里带扩展名
    m = re.search(r'([^\\/:*?"<>|\s]{1,60}(?:\.(?:docx?|xlsx?|pdf|zip|rar|7z|pptx?)))', text, re.I)
    if m:
        return re.sub(r'[\\/:*?"<>|]+', '_', m.group(1))
    # 2) Content-Disposition
    # 3) URL 末段带扩展名
    base = os.path.basename(urllib.parse.urlparse(url).path)
    base = urllib.parse.unquote(base)
    if re.search(EXT_RE, base, re.I):
        return re.sub(r'[\\/:*?"<>|]+', '_', base)
    # 4) 用文本 + 推断扩展名
    ext = guess_ext_from_ct(ct, data) or '.bin'
    stem = re.sub(r'[\\/:*?"<>|\s]+', '_', text)[:40] or (os.path.basename(title)[:20] + '_附件%d' % (idx + 1))
    return stem + ext


def valid(data, name):
    if not data or len(data) < 300:
        return False
    if data[:5] == b'<!DOC' or data[:5] == b'<html' or b'<head' in data[:400]:
        return False
    return True


def safe_dir_name(s, limit=26):
    s = re.sub(r'[\\/:*?"<>|]+', '_', str(s or ''))
    s = re.sub(r'\s+', '_', s)
    s = s.strip().rstrip('. ')
    return s[:limit].rstrip('. ')


def main():
    src = open(DOCS_JS, encoding='utf-8').read()
    i = src.index('window.SCHOOL_DOCS = ') + len('window.SCHOOL_DOCS = ')
    j = src.rindex('};')
    docs = json.loads(src[i:j + 1])

    total_saved = 0
    for school, items in sorted(docs.items()):
        picked = [d for d in items if (d.get('year') or 0) >= 2026][:3]
        if not picked:
            continue
        dest_root = os.path.join(ROOT, '院校', school, '01_官方文件')
        os.makedirs(dest_root, exist_ok=True)
        for notice in picked:
            try:
                _one(school, notice, dest_root, docs)
            except Exception as e:
                print('[%s] 处理失败（跳过）：%s' % (school, str(e)[:90]))
                continue

    with open(DOCS_JS, 'w', encoding='utf-8') as f:
        f.write('// 各校历年推免/夏令营通知（自动抓取，2026-11-03）\n')
        f.write('// year 由标题或链接推断；attachments 为已下载到本机的附件\n')
        f.write('window.SCHOOL_DOCS = ' + json.dumps(docs, ensure_ascii=False, indent=1) + ';\n')

    n_att = sum(len(d.get('attachments', [])) for v in docs.values() for d in v)
    n_doc = sum(len(v) for v in docs.values())
    print('\n完成：%d 校 / %d 条通知 / %d 个附件' % (len(docs), n_doc, n_att))


def _one(school, notice, dest_root, docs):
    """处理单条通知：已有附件目录则直接登记，否则抓详情页下载附件"""
    year = notice.get('year') or '未标年份'
    safe_title = safe_dir_name(notice['title'])
    dest = os.path.join(dest_root, '%s_%s' % (year, safe_title))

    existing = []
    if os.path.isdir(dest):
        for nm in sorted(os.listdir(dest)):
            ap = os.path.join(dest, nm)
            if os.path.isfile(ap):
                existing.append({'name': nm, 'local': os.path.relpath(ap, ROOT).replace('\\', '/'),
                                 'size': os.path.getsize(ap)})
    if existing:
        notice['attachments'] = existing
        return

    try:
        raw, headers, final = fetch(notice['url'])
    except Exception as e:
        print('[%s] 详情失败 %s' % (school, str(e)[:60]))
        return
    ct = headers.get('Content-Type', '') or ''
    if not any(k in ct.lower() for k in ['html', 'text', 'xml']):
        return
    html = decode_html(raw, headers)
    links = attach_links(html, final)
    if not links:
        return
    os.makedirs(dest, exist_ok=True)
    saved = []
    for k, (text, url) in enumerate(links[:8]):
        try:
            data, h2, _ = fetch(url, referer=final)
        except Exception:
            continue
        if not valid(data, text):
            continue
        name = build_name(text, url, h2.get('Content-Type', ''), data, k, notice['title'])
        name = re.sub(r'[\\/:*?"<>|]+', '_', name).strip().rstrip('. ')
        if len(name) > 80:
            stem, ext = os.path.splitext(name)
            name = stem[:70] + ext
        target = os.path.join(dest, name)
        if os.path.exists(target) and os.path.getsize(target) == len(data):
            continue
        with open(target, 'wb') as f:
            f.write(data)
        saved.append({'name': name, 'local': os.path.relpath(target, ROOT).replace('\\', '/'), 'size': len(data)})
        print('  [%s] %s (%d KB)' % (school, name, len(data) // 1024))
        time.sleep(0.15)
    if saved:
        notice['attachments'] = saved
    time.sleep(0.15)


if __name__ == '__main__':
    main()
