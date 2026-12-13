# -*- coding: utf-8 -*-
"""从校级「各学院汇总/实施细则/复试方案」类通知页里，抽出院系级通知，按 年份→阶段→学院 归档。

输出 data/department-notices.js:
  window.DEPT_NOTICES = [ {school, college, stage, field, year, title, url, published, source} ]
stage: 夏令营 / 推免办法 / 预报名 / 复试 / 拟录取公示 / 其他
"""
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_notices as FN

ROOT = r'D:\claude\6_保研\06_保研网站'
DOCS_JS = os.path.join(ROOT, 'data', 'school-docs.js')
OUT_JS = os.path.join(ROOT, 'data', 'department-notices.js')

SUMMARY_RE = re.compile(r'汇总|各学院|各院系|各招生单位|实施细则|复试方案|复试细则|考核细则|实施细则|学院通知')
EDU_KW = ['教育技术', '现代教育技术', '教育学', '教育科学', '教育学院', '教育学部', '教育研究院', '教师教育', '课程与教学', '师范']
CS_KW = ['计算机', '软件', '人工智能', '网络空间', '信息安全', '电子信息', '信息科学', '信息工程', '数据科学', '大数据', '智能科学', '自动化', '通信']

STAGE_RULES = [
    ('冬令营', ['冬令营', '冬季营', '寒假营', '冬校']),
    ('春令营', ['春令营', '春季营']),
    ('夏令营', ['夏令营', '暑期学校', '优秀大学生', '训练营', '体验营', '开放日']),
    ('拟录取公示', ['拟录取', '公示', '名单', '统计']),
    ('复试', ['复试', '面试', '考核', '综合考核']),
    ('预报名', ['预报名', '预报']),
    ('推免办法', ['推免', '免试', '推荐免试', '接收推荐']),
]


def classify(*texts):
    t = ' '.join([str(x) for x in texts if x])
    for name, kws in STAGE_RULES:
        if any(k in t for k in kws):
            return name
    return '其他'


def field_of(*texts):
    t = ' '.join([str(x) for x in texts if x])
    if any(k in t for k in EDU_KW):
        return '教育技术学'
    if any(k in t for k in CS_KW):
        return '计算机'
    return '其他'


def college_of(title):
    # '系' 容易误匹配「系统」，改成要求「学系」或「XX系」结尾
    m = re.search(r'([\u4e00-\u9fa5]{2,16}(?:学院|学部|研究院|研究中心|学系))', title)
    if m:
        return m.group(1)
    return ''


NOTICE_WORD = re.compile(r'通知|办法|细则|方案|公示|名单|公告|安排|要求|报名|招生|考核|实施|说明|指南|章程|简章|工作')
NOISE_WORD = re.compile(r'系统|登录|教师|学生端|管理信息|大纲|概况|简介|师资|联系方式|首页|返回|更多|栏目')


def is_real_notice(title, college):
    t = str(title or '')
    if NOISE_WORD.search(t):
        return False
    if len(t) < 10:
        return False
    if not NOTICE_WORD.search(t):
        return False
    # 标题去掉学院名后也要有实质内容（避免「化学学院」这种栏目链接）
    rest = t.replace(college, '').strip(' -/·|')
    if len(rest) < 6:
        return False
    return True


def load_docs():
    src = open(DOCS_JS, encoding='utf-8').read()
    i = src.index('window.SCHOOL_DOCS = ') + len('window.SCHOOL_DOCS = ')
    return json.loads(src[i:src.rindex('};') + 1])


ARTICLE_OK = re.compile(r'/(?:info|detail|page|content|article|news)/|\.(?:pdf|docx?|xlsx?)$|page\.htm|\?id=', re.I)
COLUMN_BAD = re.compile(r'(?:list|tzgg|index|zsgg|ggtz|sszs|newslist)\.htm$|/col/col\d+|\?urltype=tree', re.I)


def clean_page_title(t):
    t = str(t or '')
    t = re.sub(r'^各(?:学院|院系|招生单位)[^·]*?[（(]?[^）)]*[)）]?', '', t)
    t = re.sub(r'[（(](?:持续)?更新[^）)]*[)）]', '', t)
    t = re.sub(r'汇总|陆续更新|持续更新', '', t)
    return t.strip(' ·/|，,')


def main():
    docs = load_docs()
    out = []
    seen = set()
    for school, items in sorted(docs.items()):
        pages = [d for d in items if SUMMARY_RE.search(d.get('title', ''))][:3]
        if not pages:
            continue
        got = 0
        for page in pages:
            ptitle = clean_page_title(page.get('title', ''))
            stage = classify(page.get('title', ''))
            year = page.get('year') or FN.guess_year(page.get('title', ''), page.get('url', ''))
            try:
                html, final = FN.fetch(page['url'], timeout=25)
            except Exception as e:
                print('[%s] 汇总页抓取失败 %s' % (school, str(e)[:50]))
                continue
            for text, link, pub in FN.parse_links(html, final):
                if not FN.same_site(link, final):
                    continue
                if COLUMN_BAD.search(link) or not ARTICLE_OK.search(link):
                    continue
                college = college_of(text)
                if not college:
                    continue
                if NOISE_WORD.search(text):
                    continue
                # 标题：学院名 + 汇总页主题，避免只显示一个学院名
                title = (college + ' · ' + ptitle) if ptitle else college
                key = (school, link)
                if key in seen:
                    continue
                seen.add(key)
                out.append({
                    'school': school,
                    'college': college,
                    'stage': stage,
                    'field': field_of(text, college),
                    'year': year or FN.guess_year(text, link) or 0,
                    'title': title[:130],
                    'url': link,
                    'published': pub or '',
                    'source': page['url'],
                })
                got += 1
        if got:
            print('[%s] 抽出院系通知 %d 条（%d 个汇总页）' % (school, got, len(pages)))

    # 排序：年份倒序 → 阶段顺序 → 学院
    STAGE_ORDER = {'夏令营': 0, '推免办法': 1, '预报名': 2, '复试': 3, '拟录取公示': 4, '其他': 9}
    out.sort(key=lambda x: (-(x['year'] or 0), STAGE_ORDER.get(x['stage'], 9), x['college']))

    with open(OUT_JS, 'w', encoding='utf-8') as f:
        f.write('// 院系级通知（从校级汇总页自动抽取，2026-11-03）\n')
        f.write('// stage: 夏令营 / 推免办法 / 预报名 / 复试 / 拟录取公示 / 其他\n')
        f.write('window.DEPT_NOTICES = ' + json.dumps(out, ensure_ascii=False, indent=1) + ';\n')

    stat_stage, stat_school = {}, {}
    for r in out:
        stat_stage[r['stage']] = stat_stage.get(r['stage'], 0) + 1
        stat_school[r['school']] = stat_school.get(r['school'], 0) + 1
    print('\n完成：%d 条 / %d 所学校' % (len(out), len(stat_school)))
    print('阶段分布:', stat_stage)
    for s, n in sorted(stat_school.items(), key=lambda x: -x[1])[:12]:
        print('  %-12s %d' % (s, n))


if __name__ == '__main__':
    main()
