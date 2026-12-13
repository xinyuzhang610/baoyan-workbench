# -*- coding: utf-8 -*-
"""重点院校：重新深挖通知页附件（模板大多在附件里），下载并归类到材料类型。

比 harvest_attachments 更宽松的附件识别：
- href 带 /docs/ /attach/ /download/ /upload/ 等且指向 pdf/doc/docx/xls/xlsx/zip
- 链接文字含 附件/下载/模板/表格/申请表/推荐/承诺/审查/清单
校验文件头后保存到 院校/<校>/01_官方文件/<年份>_<通知标题>/
"""
import io
import json
import os
import re
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_notices as FN
import harvest_attachments as HA

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

ROOT = r'D:\claude\6_保研\06_保研网站'
DOCS_JS = os.path.join(ROOT, 'data', 'school-docs.js')

PRIORITY = ['中国人民大学', '清华大学', '北京大学', '北京航空航天大学', '北京理工大学',
            '中国农业大学', '北京师范大学', '中央民族大学', '国防科技大学', '中南大学',
            '湖南大学', '华东师范大学', '华中师范大学', '湖南师范大学']

FILE_EXT = re.compile(r'\.(docx?|xlsx?|pptx?|pdf|zip|rar)(\?|$)', re.I)
HREF_HINT = re.compile(r'(docs?/|attach|download|downfile|upload|file/|fujian|_content)', re.I)
TEXT_HINT = re.compile(r'附件|下载|模板|表格|申请表|推荐|承诺|审查|清单|登记表|报名表|自述|陈述|汇总|名单|目录')
BAD = re.compile(r'\.(jpg|jpeg|png|gif|css|js|ico|svg)$', re.I)


def load_docs():
    src = open(DOCS_JS, encoding='utf-8').read()
    i = src.index('window.SCHOOL_DOCS = ') + len('window.SCHOOL_DOCS = ')
    return json.loads(src[i:src.rindex('};') + 1])


def attach_links2(html, base):
    out = []
    for m in re.finditer(r'<a\s([^>]*)>(.*?)</a>', html, re.S | re.I):
        attrs, inner = m.group(1), m.group(2)
        hm = re.search(r'href\s*=\s*["\']([^"\']+)["\']', attrs, re.I)
        if not hm:
            continue
        href = hm.group(1).strip()
        if href.startswith(('javascript:', '#', 'mailto:')):
            continue
        text = HA.clean_text(inner)
        url = urllib.parse.urljoin(base, href)
        if BAD.search(url):
            continue
        looks_file = bool(FILE_EXT.search(url)) or bool(FILE_EXT.search(text))
        looks_hint = bool(HREF_HINT.search(url)) or bool(TEXT_HINT.search(text))
        # 排除普通内容页：网址是 /info/xxx.htm 且文字不含附件/下载类词
        is_content_page = re.search(r'/info/\d+/\d+\.(?:htm|html)$', url, re.I) and not re.search(r'附件|下载|模板|表格', text)
        if is_content_page:
            continue
        if looks_file or (looks_hint and re.search(r'(docs?/|attach|download|file/)', url, re.I)):
            if re.search(r'首页|返回|更多|登录|导航', text):
                continue
            out.append((text, url))
    seen, res = set(), []
    for t, u in out:
        if u in seen:
            continue
        seen.add(u)
        res.append((t, u))
    return res


def main():
    docs = load_docs()
    total = 0
    for school in PRIORITY:
        items = [d for d in (docs.get(school) or [])
                 if (d.get('year') or 0) >= 2026 and d.get('stage') in ('推免办法', '预报名', '复试', '夏令营')]
        if not items:
            print('[%s] 无 2026+ 通知可挖' % school)
            continue
        dest_root = os.path.join(ROOT, '院校', school, '01_官方文件')
        os.makedirs(dest_root, exist_ok=True)
        got = 0
        for notice in items[:4]:
            try:
                html, final = FN.fetch(notice['url'], timeout=25)
            except Exception as e:
                print('[%s] 详情失败 %s' % (school, str(e)[:50]))
                continue
            links = attach_links2(html, final)
            if not links:
                continue
            year = notice.get('year') or '未标年份'
            safe = re.sub(r'[\\/:*?"<>|\s]+', '_', notice['title'])[:26].strip('._ ')
            dest = os.path.join(dest_root, '%s_%s' % (year, safe))
            os.makedirs(dest, exist_ok=True)
            saved = []
            remote = []
            for k, (text, url) in enumerate(links[:8]):
                try:
                    data, headers, _ = HA.fetch(url, referer=final)
                except Exception:
                    continue
                if not HA.valid(data, text):
                    # 下载页需要验证码/登录 → 记录官网链接，让用户自己点
                    snippet = data.decode('utf-8', 'replace')[:3000]
                    if re.search(r'验证码|captcha|codeimg|请输入验证码|请登录|登录后', snippet, re.I):
                        reason = '需验证码' if re.search(r'验证码|captcha|codeimg', snippet, re.I) else '需登录'
                        remote.append({'name': text or os.path.basename(url)[:40], 'url': url, 'reason': reason})
                        print('  [%s] 记录远程模板：%s（%s）' % (school, (text or '')[:30], reason))
                    continue
                name = HA.build_name(text, url, headers.get('Content-Type', ''), data, k, notice['title'])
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
                got += 1
                time.sleep(0.12)
            if saved:
                merged = {a['local']: a for a in notice.get('attachments', [])}
                for a in saved:
                    merged[a['local']] = a
                notice['attachments'] = list(merged.values())
            if remote:
                rmap = {a['url']: a for a in notice.get('remote_attachments', [])}
                for a in remote:
                    rmap[a['url']] = a
                notice['remote_attachments'] = list(rmap.values())
        total += got
        print('[%s] 本轮新增附件 %d 个' % (school, got))

    with open(DOCS_JS, 'w', encoding='utf-8') as f:
        f.write('// 各校历年推免/夏令营通知（自动抓取 2026-11-03；year=通知年度，published=发布日期，stage=阶段）\n')
        f.write('window.SCHOOL_DOCS = ' + json.dumps(docs, ensure_ascii=False, indent=1) + ';\n')
    print('\n合计新增附件：%d 个' % total)


if __name__ == '__main__':
    main()
