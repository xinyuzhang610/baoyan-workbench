# -*- coding: utf-8 -*-
"""
从各校研究生招生「通知公告」栏目抓取历年推免 / 夏令营通知链接，
并（对重点院校）把通知页面里的附件下载到该院校的 01_官方文件 目录。

输出：
  data/school-docs.js   按学校/年份归档的通知链接
  院校/<学校>/01_官方文件/<年份>_<标题>/<附件>
"""
import io
import json
import os
import re
import ssl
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

KEEP_KEYWORDS = ['推免', '免试', '夏令营', '预推免', '接收推荐', '优秀大学生', '暑期学校']
BAD_KEYWORDS = ['本科招生', '高考', '专升本', '博士招生简章', '港澳台']


def _ssl_ctx(insecure=False):
    ctx = ssl.create_default_context()
    if insecure:
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        try:
            ctx.options |= ssl.OP_LEGACY_SERVER_CONNECT
        except Exception:
            pass
        try:
            ctx.set_ciphers('DEFAULT@SECLEVEL=1')
        except Exception:
            pass
    return ctx


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={
        'User-Agent': UA,
        'Accept': 'text/html,application/xhtml+xml',
        'Accept-Language': 'zh-CN,zh;q=0.9',
    })
    raw = None
    last = None
    for insecure in (False, True):     # 部分高校站点需要放宽 TLS（如国防科大）
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=_ssl_ctx(insecure)) as r:
                raw = r.read()
                ctype = r.headers.get('Content-Type', '')
                final = r.geturl()
            break
        except Exception as e:
            last = e
            continue
    if raw is None:
        raise last if last else RuntimeError('fetch failed')
    chars = []
    m = re.search(r'charset=([\w-]+)', ctype, re.I)
    if m:
        chars.append(m.group(1))
    chars += ['utf-8', 'gb18030', 'gbk']
    for enc in chars:
        try:
            return raw.decode(enc, errors='strict'), final
        except Exception:
            continue
    return raw.decode('utf-8', errors='replace'), final


def clean_text(s):
    s = re.sub(r'<[^>]+>', '', s)
    s = (s.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&lt;', '<')
         .replace('&gt;', '>').replace('&quot;', '"').replace('&#39;', "'"))
    return re.sub(r'\s+', ' ', s).strip()


def inner_title(inner):
    """优先取 a 内的标题节点（class 含 bt/title/tit/name），避免把日期和摘要拼进标题"""
    m = re.search(r'<(?:div|span|h\d|p)[^>]*class="[^"]*(?:bt|title|tit|name)[^"]*"[^>]*>(.*?)</(?:div|span|h\d|p)>',
                  inner, re.S | re.I)
    if m:
        t = clean_text(m.group(1))
        if len(t) >= 4:
            return t
    t = clean_text(inner)
    return t[:120]


def inner_date(inner):
    m = re.search(r'(20\d{2})\s*[-./年]\s*(\d{1,2})\s*[-./月]\s*(\d{1,2})', inner)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1 <= mo <= 12 and 1 <= d <= 31:
            return '%04d-%02d-%02d' % (y, mo, d)
    return None


ASSET_EXT = re.compile(r'\.(?:jpg|jpeg|png|gif|bmp|css|js|ico|svg|mp4|mp3|rar|7z|zip|docx?|xlsx?|pptx?)($|\?)', re.I)
PAGE_OK = re.compile(r'\.(?:htm|html|shtml|jsp|jspx|php|aspx?|view|detail|pdf)($|[?#])', re.I)


def parse_links(html, base):
    out = []
    for m in re.finditer(r'<a\s([^>]*)>(.*?)</a>', html, re.S | re.I):
        attrs, inner = m.group(1), m.group(2)
        hm = re.search(r'href\s*=\s*["\']([^"\']+)["\']', attrs, re.I)
        if not hm:
            continue
        href = hm.group(1).strip()
        if href.startswith(('javascript:', 'mailto:', '#')):
            continue
        text = inner_title(inner)
        if not text or len(text) < 4:
            continue
        url = urllib.parse.urljoin(base, href)
        out.append((text, url, inner_date(inner)))
    return out


def guess_year(text, url):
    m = re.search(r'(20\d{2})\s*[年\-/.]', text)
    if m:
        return int(m.group(1))
    m = re.search(r'(20\d{2})', text)
    if m:
        return int(m.group(1))
    m = re.search(r'(20\d{2})', url)
    if m:
        return int(m.group(1))
    return None


def reg_domain(u):
    """取注册域：pku.edu.cn / ccnu.edu.cn；用于放行同校各院系子站"""
    try:
        host = urllib.parse.urlparse(u).netloc.split(':')[0].lower()
    except Exception:
        return ''
    parts = host.split('.')
    if len(parts) >= 3 and parts[-2] in ('edu', 'com', 'gov', 'org', 'net') and parts[-1] == 'cn':
        return '.'.join(parts[-3:])
    return '.'.join(parts[-2:])


def same_site(u, base):
    a, b = reg_domain(u), reg_domain(base)
    return bool(a) and a == b


def collect(school, list_urls):
    """从通知列表页收集候选通知"""
    found = []
    for lu in list_urls:
        if not lu:
            continue
        try:
            html, final = fetch(lu)
        except Exception as e:
            print('  [列表抓取失败] %s %s -> %s' % (school, lu, e))
            continue
        for text, url, pub in parse_links(html, final):
            if not any(k in text for k in KEEP_KEYWORDS):
                continue
            if any(k in text for k in BAD_KEYWORDS):
                continue
            if not same_site(url, final):
                continue
            # 允许：普通内容页、详情页（无扩展名但含 detail/view/list）、直链 PDF；排除图片/脚本/附件类
            if ASSET_EXT.search(url):
                continue
            if not (PAGE_OK.search(url) or re.search(r'/(?:detail|view|list|article|content|news|info)\b', url, re.I)):
                continue
            y = guess_year(text, url)
            rec = {'title': text, 'url': url, 'year': y}
            if pub:
                rec['published'] = pub
            found.append(rec)
    # 去重 + 排序
    seen, uniq = set(), []
    for f in found:
        if f['url'] in seen:
            continue
        seen.add(f['url'])
        uniq.append(f)
    uniq.sort(key=lambda x: (-(x['year'] or 0), x['title']))
    return uniq


ATTACH_RE = re.compile(r'href\s*=\s*["\']([^"\']+\.(?:docx?|xlsx?|pdf|zip|rar|pptx?))["\']', re.I)
DOWNLOAD_HINT = re.compile(r'(download|DownloadAttach|attach)', re.I)


def harvest_attachments(school, notice, dest_root, max_att=6):
    """抓通知详情页里的附件并下载"""
    try:
        html, final = fetch(notice['url'])
    except Exception as e:
        print('  [详情抓取失败] %s -> %s' % (notice['url'], e))
        return []
    links = []
    for m in re.finditer(r'<a\s([^>]*)>(.*?)</a>', html, re.S | re.I):
        attrs, inner = m.group(1), m.group(2)
        hm = re.search(r'href\s*=\s*["\']([^"\']+)["\']', attrs, re.I)
        if not hm:
            continue
        href = hm.group(1).strip()
        text = clean_text(inner)
        low = href.lower()
        is_attach = bool(ATTACH_RE.search(href)) or bool(DOWNLOAD_HINT.search(href))
        # 附件链接往往文本是「附件1…docx」或含 .docx；排除普通内容页
        looks_like_file = bool(re.search(r'\.(docx?|xlsx?|pdf|zip|rar|pptx?)(\?|$)', low)) or 'download' in low
        if is_attach and (looks_like_file or text.lower().endswith(('.docx', '.doc', '.pdf', '.xlsx', '.xls', '.zip'))):
            links.append((text or os.path.basename(href), urllib.parse.urljoin(final, href)))
    if not links:
        return []
    year = notice.get('year') or '未标年份'
    safe_title = re.sub(r'[\\/:*?"<>|\s]+', '_', notice['title'])[:40]
    dest = os.path.join(dest_root, '%s_%s' % (year, safe_title))
    os.makedirs(dest, exist_ok=True)
    saved = []
    for i, (text, url) in enumerate(links[:max_att]):
        name = os.path.basename(urllib.parse.urlparse(url).path) or ('附件%d' % (i + 1))
        name = urllib.parse.unquote(name)
        if not re.search(r'\.(docx?|xlsx?|pdf|zip|rar|pptx?)$', name, re.I):
            name = '%s_%s%s' % (safe_title[:20], i + 1, '.bin')
        name = re.sub(r'[\\/:*?"<>|]+', '_', name)
        target = os.path.join(dest, name)
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA, 'Referer': final})
            with urllib.request.urlopen(req, timeout=25) as r:
                data = r.read()
            if len(data) < 200:
                continue
            with open(target, 'wb') as f:
                f.write(data)
            saved.append({'name': name, 'local': os.path.relpath(target, ROOT).replace('\\', '/'), 'size': len(data)})
            print('    [附件] %s (%d KB)' % (name, len(data) // 1024))
        except Exception as e:
            print('    [附件失败] %s -> %s' % (name, str(e)[:80]))
    return saved


def load_notice_urls():
    """从 data/school-links.js 里提取每所学校的 notice 列表页 URL"""
    p = os.path.join(ROOT, 'data', 'school-links.js')
    with open(p, encoding='utf-8') as f:
        src = f.read()
    urls = {}
    # 逐个对象块解析
    for m in re.finditer(r"'([^']+)'\s*:\s*\{([^{}]*)\}", src, re.S):
        name, body = m.group(1), m.group(2)
        nu = re.search(r"notice:\s*'([^']+)'", body)
        uu = re.search(r"url:\s*'([^']+)'", body)
        lst = []
        if nu and nu.group(1):
            lst.append(nu.group(1))
        if uu and uu.group(1):
            lst.append(uu.group(1))
        if lst:
            urls[name] = lst
    # 湖师大补充：招生考试-硕士招考栏目
    urls.setdefault('湖南师范大学', [])
    urls['湖南师范大学'] = ['https://yjsy.hunnu.edu.cn/zsks/sszk1.htm',
                        'https://yjsy.hunnu.edu.cn/zsks/sszk2.htm']
    return urls


def load_schools():
    with open(os.path.join(ROOT, 'data', 'schools.json'), encoding='utf-8') as f:
        return json.load(f)


PRIORITY = ['湖南师范大学', '中南大学', '湖南大学', '国防科技大学', '湘潭大学',
            '北京师范大学', '华东师范大学', '华中科技大学', '浙江大学']


def main():
    urls = load_notice_urls()
    schools = load_schools()
    by_name = {s['name']: s for s in schools}
    docs = {}
    for name, lu in sorted(urls.items()):
        if name not in by_name:
            continue
        print('[%s] 抓取通知列表…' % name)
        items = collect(name, lu)
        # 只保留带年份且有推免/夏令营关键词的
        items = [i for i in items if i['year'] and i['year'] >= 2023]
        if items:
            docs[name] = items[:12]
            print('  找到 %d 条（%s）' % (len(items), '、'.join(str(y) for y in sorted({i['year'] for i in items}, reverse=True))))
        else:
            print('  未找到可用通知（栏目结构可能不同）')
        time.sleep(0.4)

    # 附件下载（重点院校，最多 2 条通知）
    print('\n=== 下载重点院校通知附件 ===')
    for name in PRIORITY:
        if name not in docs:
            continue
        dest = os.path.join(ROOT, '院校', name, '01_官方文件')
        os.makedirs(dest, exist_ok=True)
        picked = [d for d in docs[name] if d['year'] >= 2026][:2]
        for notice in picked:
            print('[%s] %s' % (name, notice['title'][:40]))
            saved = harvest_attachments(name, notice, dest)
            if saved:
                notice['attachments'] = saved

    out = os.path.join(ROOT, 'data', 'school-docs.js')
    with open(out, 'w', encoding='utf-8') as f:
        f.write('// 各校历年推免/夏令营通知（自动抓取，2026-11-03）\n')
        f.write('// year 由标题或链接推断；attachments 为已下载到本机的附件\n')
        f.write('window.SCHOOL_DOCS = ' + json.dumps(docs, ensure_ascii=False, indent=1) + ';\n')
    total = sum(len(v) for v in docs.values())
    atts = sum(len([a for a in d.get('attachments', [])]) for v in docs.values() for d in v)
    print('\n完成：%d 所学校 / %d 条通知 / %d 个已下载附件 -> %s' % (len(docs), total, atts, out))


if __name__ == '__main__':
    main()
