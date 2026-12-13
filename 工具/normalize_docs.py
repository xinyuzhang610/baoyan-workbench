# -*- coding: utf-8 -*-
"""规范化通知数据：统一"通知年度"口径、补 published、去重、补抓湖南大学"""
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ROOT = r'D:\claude\6_保研\06_保研网站'
DOCS_JS = os.path.join(ROOT, 'data', 'school-docs.js')
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
        ct = r.headers.get('Content-Type', '')
        for enc in ([re.search(r'charset=([\w-]+)', ct, re.I).group(1)] if re.search(r'charset=([\w-]+)', ct, re.I) else []) + ['utf-8', 'gb18030', 'gbk']:
            try:
                return raw.decode(enc), r.geturl()
            except Exception:
                continue
        return raw.decode('utf-8', 'replace'), r.geturl()


def parse_meta(title):
    """从标题里抽通知年度与发布日期"""
    t = str(title or '')
    # 日期前缀形如 2026 09.18 / 2026-07-22 / 162026.10 / 2026.09
    pub = None
    m = re.search(r'(20\d{2})\s*[-./年]\s*(\d{1,2})\s*[-./月]\s*(\d{1,2})', t)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1 <= mo <= 12 and 1 <= d <= 31:
            pub = '%04d-%02d-%02d' % (y, mo, d)
    else:
        m = re.search(r'(20\d{2})\s*[-./年]\s*(\d{1,2})\b', t)
        if m:
            y, mo = int(m.group(1)), int(m.group(2))
            if 1 <= mo <= 12:
                pub = '%04d-%02d' % (y, mo)
    # 通知年度：优先取"20XX年"（且后面跟 年），其次标题里第一个 20XX
    my = re.search(r'(20\d{2})\s*年', t)
    if my:
        return int(my.group(1)), pub
    my = re.search(r'(20\d{2})', t)
    if my:
        return int(my.group(1)), pub
    return None, pub


def norm_key(title):
    t = str(title or '')
    t = re.sub(r'^\s*\d{0,4}\s*20\d{2}\s*[-./年]?\s*\d{1,2}\s*[-./月]?\s*\d{0,2}\s*', '', t)  # 去掉开头日期
    t = re.sub(r'[（(]\s*更新中\s*[)）]|[（(]\s*陆续更新中\s*[)）]', '', t)
    t = re.sub(r'[\s\-－—·、，,。:：;；!！?？"“”\'‘’()（）\[\]【】/\\|]', '', t)
    return t


def main():
    src = open(DOCS_JS, encoding='utf-8').read()
    i = src.index('window.SCHOOL_DOCS = ') + len('window.SCHOOL_DOCS = ')
    docs = json.loads(src[i:src.rindex('};') + 1])

    stats = {'re_year': 0, 'dedup': 0}
    for school, items in docs.items():
        out = {}
        for it in items:
            y, pub = parse_meta(it.get('title', ''))
            if y and y != it.get('year'):
                it['year'] = y
                stats['re_year'] += 1
            elif y:
                it['year'] = y
            if pub and not it.get('published'):
                it['published'] = pub
            k = norm_key(it.get('title', ''))
            if not k:
                k = it.get('url', '')
            old = out.get(k)
            if old is None:
                out[k] = it
            else:
                stats['dedup'] += 1
                # 保留附件更多/正文更完整的一条，合并附件
                keep, drop = (it, old) if len(it.get('attachments', [])) > len(old.get('attachments', [])) else (old, it)
                merged = dict(keep)
                atts = {a['local']: a for a in keep.get('attachments', [])}
                for a in drop.get('attachments', []):
                    atts.setdefault(a['local'], a)
                if atts:
                    merged['attachments'] = list(atts.values())
                if 'published' not in merged and drop.get('published'):
                    merged['published'] = drop['published']
                out[k] = merged
        items = list(out.values())
        items.sort(key=lambda x: x.get('published') or '', reverse=True)
        items.sort(key=lambda x: -(x.get('year') or 0))
        docs[school] = items

    # 湖南大学：补抓推免栏目
    print('补抓湖南大学推免栏目…')
    extra = []
    for lu in ['https://gra.hnu.edu.cn/zsxx/sszs/tms.htm', 'https://gra.hnu.edu.cn/zsxx/sszs.htm']:
        try:
            html, final = fetch(lu)
        except Exception as e:
            print('  失败', lu, str(e)[:60])
            continue
        for m in re.finditer(r'<a\s[^>]*href="([^"]+)"[^>]*>(.*?)</a>', html, re.S | re.I):
            href, txt = m.group(1), re.sub(r'<[^>]+>', '', m.group(2)).strip()
            if not txt or not any(k in txt for k in ['推免', '免试', '夏令营']):
                continue
            url = href if href.startswith('http') else __import__('urllib.parse', fromlist=['urljoin']).urljoin(final, href)
            y, pub = parse_meta(txt)
            if y and y >= 2025:
                extra.append({'title': txt, 'url': url, 'year': y, 'published': pub or ''})
        if extra:
            break
    if extra:
        seen = {norm_key(x['title']) for x in docs.get('湖南大学', [])}
        add = [x for x in extra if norm_key(x['title']) not in seen]
        docs.setdefault('湖南大学', []).extend(add)
        docs['湖南大学'].sort(key=lambda x: (-(x.get('year') or 0), x.get('published') or ''))
        print('  补到 %d 条（新增 %d）' % (len(extra), len(add)))
    else:
        print('  没抓到可用条目（该站栏目结构特殊）')

    with open(DOCS_JS, 'w', encoding='utf-8') as f:
        f.write('// 各校历年推免/夏令营通知（自动抓取 2026-11-03；year=通知年度，published=发布日期）\n')
        f.write('window.SCHOOL_DOCS = ' + json.dumps(docs, ensure_ascii=False, indent=1) + ';\n')

    n_doc = sum(len(v) for v in docs.values())
    n_att = sum(len(d.get('attachments', [])) for v in docs.values() for d in v)
    yrs = {}
    for v in docs.values():
        for d in v:
            yrs[d.get('year')] = yrs.get(d.get('year'), 0) + 1
    print('\n完成：%d 校 / %d 条通知 / %d 个附件引用' % (len(docs), n_doc, n_att))
    print('年份分布：', dict(sorted((k, v) for k, v in yrs.items() if k)))
    print('修正年份 %d 条，合并重复 %d 条' % (stats['re_year'], stats['dedup']))


if __name__ == '__main__':
    main()
