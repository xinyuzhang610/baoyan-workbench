# -*- coding: utf-8 -*-
"""核验各校「推免/通知公告」「夏令营」入口是否真的指向有推免/夏令营条目的列表页"""
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_notices as FN

ROOT = r'D:\claude\6_保研\06_保研网站'
LINKS_JS = os.path.join(ROOT, 'data', 'school-links.js')
OUT_JSON = os.path.join(ROOT, 'data', 'link-status.json')

KEY = ['推免', '免试', '夏令营', '优秀大学生', '预推免']
BAD = ['Copyright', '404', '找不到']


def load_links():
    src = open(LINKS_JS, encoding='utf-8').read()
    out = {}
    for m in re.finditer(r"'([^']+)'\s*:\s*\{([^{}]*)\}", src, re.S):
        name, body = m.group(1), m.group(2)
        rec = {}
        for k in ('url', 'notice', 'xly', 'tms'):
            mm = re.search(r"%s:\s*'([^']*)'" % k, body)
            if mm and mm.group(1):
                rec[k] = mm.group(1)
        if rec:
            out[name] = rec
    return out


def check(name, kind, url):
    rec = {'school': name, 'kind': kind, 'url': url}
    try:
        html, final = FN.fetch(url, timeout=25)
    except Exception as e:
        rec.update(verdict='失败', detail=str(e)[:80])
        return rec
    rec['final'] = final
    links = FN.parse_links(html, final)
    hits = []
    for text, u, pub in links:
        if any(k in text for k in KEY):
            y = FN.guess_year(text, u)
            hits.append({'title': text[:60], 'year': y, 'url': u[:100], 'published': pub})
    rec['hits'] = hits[:8]
    rec['hits_count'] = len(hits)
    if not hits:
        # 有些列表页正文不在 <a> 里（如 JS 表格），再看整页关键词
        raw_hits = sum(html.count(k) for k in KEY)
        if raw_hits >= 3:
            rec.update(verdict='可疑', detail='页面含关键词 %d 处但解析不到标题链接（可能 AJAX/表格渲染）' % raw_hits)
        else:
            rec.update(verdict='可疑', detail='整页几乎无推免/夏令营关键词，可能栏目不对')
        return rec
    years = [h['year'] for h in hits if h['year']]
    latest = max(years) if years else None
    if latest and latest >= 2026:
        rec.update(verdict='正常', detail='命中 %d 条，最新 %s 年' % (len(hits), latest))
    elif latest:
        rec.update(verdict='偏旧', detail='命中 %d 条，最新只到 %s 年' % (len(hits), latest))
    else:
        rec.update(verdict='可疑', detail='命中 %d 条但推断不出年份' % len(hits))
    return rec


def main():
    links = load_links()
    results = []
    for name in sorted(links):
        rec = links[name]
        for kind in ('notice', 'xly'):
            url = rec.get(kind)
            if not url:
                continue
            r = check(name, kind, url)
            results.append(r)
            print('[%-6s] %-14s %-6s %s' % (r['verdict'], name, kind, r.get('detail', '')))
            if r.get('hits'):
                for h in r['hits'][:3]:
                    print('        %s %s' % (h['year'] or '?', h['title'][:46]))

    with open(OUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=1)

    stat = {}
    for r in results:
        stat[r['verdict']] = stat.get(r['verdict'], 0) + 1
    print('\n汇总：', stat)
    print('异常清单：')
    for r in results:
        if r['verdict'] != '正常':
            print('  -', r['school'], r['kind'], r['verdict'], '|', r.get('detail', ''))


if __name__ == '__main__':
    main()
