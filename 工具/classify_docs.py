# -*- coding: utf-8 -*-
"""给每条通知打阶段标签并按「年份 → 阶段 → 日期」排序，重写 school-docs.js"""
import io
import json
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ROOT = r'D:\claude\6_保研\06_保研网站'
DOCS_JS = os.path.join(ROOT, 'data', 'school-docs.js')

# 时间线顺序：夏令营 → 推免办法 → 预报名 → 复试 → 拟录取公示 → 其他
STAGES = [
    ('夏令营', ['夏令营', '暑期学校', '优秀大学生']),
    ('拟录取公示', ['拟录取', '公示', '名单', '结果', '统计']),
    ('复试', ['复试', '面试', '考核']),
    ('预报名', ['预报名', '预报']),
    ('推免办法', ['推免', '免试', '推荐免试', '接收推荐']),
]
STAGE_ORDER = {name: i for i, (name, _) in enumerate(STAGES)}
STAGE_ORDER['其他'] = 99


def classify(title, url=''):
    t = str(title or '')
    for name, kws in STAGES:
        if any(k in t for k in kws):
            return name
    return '其他'


def clean_title(title):
    """清洗列表页带出来的日期前缀/后缀、HTML 实体与省略号"""
    import html as _html
    t = _html.unescape(str(title or '')).strip()
    t = re.sub(r'^\d{0,4}\s*20\d{2}\s*[-./年\s]\s*\d{1,2}\s*[-./月\s]?\s*\d{0,2}\s*', '', t)   # 前缀日期
    t = re.sub(r'\s*20\d{2}\s*[-./]\s*\d{1,2}\s*[-./]\s*\d{1,2}\s*$', '', t)                  # 后缀日期
    t = re.sub(r'\s*\.{2,}\s*$', '', t)
    t = re.sub(r'\s*…\s*$', '', t)
    t = re.sub(r'\s+', ' ', t).strip()
    # 兜底：前缀被吃掉后可能剩下「27年…」，补回世纪
    m = re.match(r'^(\d{2})年', t)
    if m and 0 < int(m.group(1)) < 50:
        t = '20' + t
    return t or str(title or '').strip()


def notice_year(title, fallback=None):
    """通知年度：优先取标题里的「20XX年」；没有则沿用原值"""
    m = re.search(r'(20\d{2})\s*年', str(title or ''))
    if m:
        y = int(m.group(1))
        if 2000 <= y <= 2100:
            return y
    return fallback


def main():
    src = open(DOCS_JS, encoding='utf-8').read()
    i = src.index('window.SCHOOL_DOCS = ') + len('window.SCHOOL_DOCS = ')
    docs = json.loads(src[i:src.rindex('};') + 1])

    cnt = {}
    for school, items in docs.items():
        for it in items:
            it['title'] = clean_title(it.get('title', ''))
            it['year'] = notice_year(it['title'], it.get('year'))
            it['stage'] = classify(it.get('title', ''), it.get('url', ''))
            cnt[it['stage']] = cnt.get(it['stage'], 0) + 1
        # 三次稳定排序：日期倒序 → 阶段顺序 → 年份倒序（最终效果：年份 ↓、阶段按时间线、同阶段内最新在前）
        items.sort(key=lambda x: x.get('published') or '', reverse=True)
        items.sort(key=lambda x: STAGE_ORDER.get(x.get('stage'), 99))
        items.sort(key=lambda x: -(x.get('year') or 0))
        docs[school] = items

    with open(DOCS_JS, 'w', encoding='utf-8') as f:
        f.write('// 各校历年推免/夏令营通知（自动抓取 2026-11-03；year=通知年度，published=发布日期，stage=阶段）\n')
        f.write('window.SCHOOL_DOCS = ' + json.dumps(docs, ensure_ascii=False, indent=1) + ';\n')

    print('阶段分布：', dict(sorted(cnt.items(), key=lambda x: STAGE_ORDER.get(x[0], 99))))
    print('总条数：', sum(len(v) for v in docs.values()))
    # 抽样打印一所学校
    for name in ['中南大学', '湖南师范大学', '北京师范大学']:
        print('\n=== %s ===' % name)
        for d in (docs.get(name) or [])[:8]:
            print('  %s %-6s %s' % (d.get('year'), d.get('stage'), (d.get('title') or '')[:38]))


if __name__ == '__main__':
    main()
