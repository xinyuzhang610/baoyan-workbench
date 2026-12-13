# -*- coding: utf-8 -*-
"""检查更新：重扫各校通知栏目与学院栏目，找出「新出现的」推免/夏令营/复试通知。

输出 data/updates.js：
  window.UPDATES = { checkedAt, newItems:[{school,title,url,year,stage,foundFrom}], totalKnown, scanned }
新条目同时会追加进 data/school-docs.js（这样院校详情页也能看到）。
"""
import io
import json
import os
import re
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_notices as FN
import build_dept_notices as BDN

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ROOT = r'D:\claude\6_保研\06_保研网站'
DOCS_JS = os.path.join(ROOT, 'data', 'school-docs.js')
LINKS_JS = os.path.join(ROOT, 'data', 'school-links.js')
DEPT_JS = os.path.join(ROOT, 'data', 'department-camps.js')
DEPTN_JS = os.path.join(ROOT, 'data', 'department-notices.js')
OUT_JS = os.path.join(ROOT, 'data', 'updates.js')

KEY = re.compile(r'推免|免试|夏令营|冬令营|春令营|冬季营|春季营|预推免|优秀大学生|'
                 r'暑期学校|训练营|体验营|开放日|复试|综合考核|报名启动')
DROP = re.compile(
    r'奖学金|助学金|奖励金|优秀学生|标兵|入党|党员|招聘|人才引进|学术报告|讲座|沙龙|'
    r'申请-考核|攻读博士学位|博士后|微专业|辅修|课程表|培养方案|开题|答辩|离校|就业|实习|招聘会'
)


def interesting(text):
    """过滤掉与推免无关或纯博士的通知"""
    t = str(text or '')
    if not KEY.search(t):
        return False
    if DROP.search(t):
        return False
    if '博士' in t and not re.search(r'直博|硕士|推免|免试|推荐免试', t):
        return False
    return True


def load_js(path, marker, opener='{'):
    src = open(path, encoding='utf-8').read()
    start = src.index(marker) + len(marker)
    close = '}' if opener == '{' else ']'
    depth, end = 0, start
    for i in range(start, len(src)):
        if src[i] == opener:
            depth += 1
        elif src[i] == close:
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    return json.loads(src[start:end])


def load_json_js(path, marker, opener):
    try:
        return load_js(path, marker, opener)
    except Exception:
        return {} if opener == '{' else []


def main():
    docs = load_js(DOCS_JS, 'window.SCHOOL_DOCS = ')
    links = load_json_js(LINKS_JS, 'window.SCHOOL_LINKS = ', '{')
    dept = load_json_js(DEPT_JS, 'window.DEPT_LINKS = ', '{')

    known = set()
    for school, items in docs.items():
        for d in items:
            known.add(d.get('url'))
    # 已收录的院系通知 / 院系夏令营也要算「已知」，否则会把旧条目报成新增
    for school, lst in (load_json_js(DEPT_JS, 'window.DEPT_CAMPS = ', '{') or {}).items():
        for c in lst:
            if c.get('url'):
                known.add(c['url'])
    for n in (load_json_js(DEPTN_JS, 'window.DEPT_NOTICES = ', '[') or []):
        if n.get('url'):
            known.add(n['url'])

    new_items = []
    scanned = 0
    school_list_sources = []   # (school, url, kind)
    for school, rec in links.items():
        for kind in ('xly', 'notice'):
            u = rec.get(kind)
            if u:
                school_list_sources.append((school, u, '校级' + ('夏令营' if kind == 'xly' else '通知')))
    dept_list_sources = []
    for school, lst in (dept or {}).items():
        for l in lst:
            if l.get('url'):
                dept_list_sources.append((school, l['url'], '学院·' + (l.get('college') or '')))

    for school, url, kind in school_list_sources + dept_list_sources:
        try:
            html, final = FN.fetch(url, timeout=25)
        except Exception:
            continue
        scanned += 1
        for text, link, pub in FN.parse_links(html, final):
            if not interesting(text):
                continue
            if FN.ASSET_EXT.search(link):
                continue
            if re.search(r'首页|返回|更多|登录|学院简介', text):
                continue
            if link in known:
                continue
            y = FN.guess_year(text, link) or FN.guess_year(pub or '', link) or 0
            if y and y < 2026:
                continue
            stage = BDN.classify(text)
            new_items.append({
                'school': school, 'title': text[:120], 'url': link,
                'year': y, 'stage': stage, 'foundFrom': kind,
                'published': pub or '',
            })
            known.add(link)
        time.sleep(0.15)

    # 去重
    seen, uniq = set(), []
    for n in new_items:
        k = (n['school'], n['url'])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(n)
    uniq.sort(key=lambda x: (-(x.get('year') or 0), x['school']))

    now = datetime.now().strftime('%Y-%m-%d %H:%M')
    with open(OUT_JS, 'w', encoding='utf-8') as f:
        f.write('// 更新检查结果（check_updates.py 生成）\n')
        f.write('window.UPDATES = ' + json.dumps({
            'checkedAt': now, 'scanned': scanned,
            'newCount': len(uniq), 'newItems': uniq,
        }, ensure_ascii=False, indent=1) + ';\n')

    print('检查时间：%s | 扫描 %d 个栏目 | 新发现 %d 条' % (now, scanned, len(uniq)))
    for n in uniq[:20]:
        print('  [%s] %s %s' % (n['school'], n['year'] or '?', n['title'][:50]))


if __name__ == '__main__':
    main()
