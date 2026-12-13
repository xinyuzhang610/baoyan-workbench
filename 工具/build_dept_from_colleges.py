# -*- coding: utf-8 -*-
"""从已收录的「学院栏目页」抓院系级通知（推免/夏令营/预报名/复试/拟录取），补充 department-notices.js。

学院栏目来源：data/department-camps.js 里的 DEPT_LINKS（人工核实的学院通知公告页）。
"""
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_notices as FN
import build_dept_notices as BDN

ROOT = r'D:\claude\6_保研\06_保研网站'
DEPT_JS = os.path.join(ROOT, 'data', 'department-camps.js')
OUT_JS = os.path.join(ROOT, 'data', 'department-notices.js')

KEEP = re.compile(r'推免|免试|夏令营|暑期学校|训练营|预推免|复试|综合考核|拟录取|公示|名单|实施细则|工作办法|招生办法|报名通知|考核细则|复试方案')
BAD = re.compile(r'系统|登录|教师|学生端|管理信息|概况|简介|师资|联系方式|首页|返回|更多|栏目|招聘|党建|学术报告|讲座')


def load_dept_links():
    src = open(DEPT_JS, encoding='utf-8').read()
    marker = 'window.DEPT_LINKS = '
    start = src.index(marker) + len(marker)
    depth, end = 0, start
    for i in range(start, len(src)):
        if src[i] == '{':
            depth += 1
        elif src[i] == '}':
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    return json.loads(src[start:end])


def load_existing():
    try:
        src = open(OUT_JS, encoding='utf-8').read()
        marker = 'window.DEPT_NOTICES = '
        start = src.index(marker) + len(marker)
        depth, end = 0, start
        for i in range(start, len(src)):
            if src[i] == '[':
                depth += 1
            elif src[i] == ']':
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break
        return json.loads(src[start:end])
    except Exception as e:
        print('读取已有 department-notices.js 失败：', str(e)[:80])
        return []


def main():
    links = load_dept_links()
    out = load_existing()
    seen = {(x['school'], x['url']) for x in out}
    added = 0

    for school, list_ in sorted(links.items()):
        for l in list_:
            url = l.get('url')
            if not url:
                continue
            college = l.get('college', '')
            field = l.get('field', '其他')
            # 跳过校级汇总/系统入口类
            if re.search(r'夏令营统一报名|报名系统|研招网|研究生院', college):
                pass
            try:
                html, final = FN.fetch(url, timeout=25)
            except Exception as e:
                print('[%s] %s 抓取失败 %s' % (school, college[:12], str(e)[:40]))
                continue
            got = 0
            for text, link, pub in FN.parse_links(html, final):
                if not KEEP.search(text):
                    continue
                if BAD.search(text):
                    continue
                if not FN.same_site(link, final):
                    continue
                if re.search(r'\.(?:jpg|jpeg|png|gif|css|js|ico)$', link, re.I):
                    continue
                year = FN.guess_year(text, link) or FN.guess_year(pub or '', link)
                if not year or year < 2025:
                    continue
                stage = BDN.classify(text)
                if stage == '其他':
                    continue
                key = (school, link)
                if key in seen:
                    continue
                seen.add(key)
                out.append({
                    'school': school,
                    'college': BDN.college_of(text) or college,
                    'stage': stage,
                    'field': BDN.field_of(text, college) if BDN.field_of(text, college) != '其他' else field,
                    'year': year,
                    'title': text[:130],
                    'url': link,
                    'published': pub or '',
                    'source': url,
                })
                got += 1
                added += 1
            if got:
                print('[%s · %s] 新增 %d 条' % (school, college[:16], got))

    STAGE_ORDER = {'夏令营': 0, '推免办法': 1, '预报名': 2, '复试': 3, '拟录取公示': 4, '其他': 9}
    out.sort(key=lambda x: (-(x.get('year') or 0), STAGE_ORDER.get(x.get('stage'), 9), x.get('school', ''), x.get('college', '')))

    with open(OUT_JS, 'w', encoding='utf-8') as f:
        f.write('// 院系级通知（校级汇总页 + 学院栏目页自动抽取，2026-11-03）\n')
        f.write('// stage: 夏令营 / 推免办法 / 预报名 / 复试 / 拟录取公示 / 其他\n')
        f.write('window.DEPT_NOTICES = ' + json.dumps(out, ensure_ascii=False, indent=1) + ';\n')

    stat_school, stat_stage = {}, {}
    for r in out:
        stat_school[r['school']] = stat_school.get(r['school'], 0) + 1
        stat_stage[r['stage']] = stat_stage.get(r['stage'], 0) + 1
    print('\n合计：%d 条 / %d 所学校（本次新增 %d）' % (len(out), len(stat_school), added))
    print('阶段分布:', stat_stage)
    for s, n in sorted(stat_school.items(), key=lambda x: -x[1]):
        print('  %-12s %d' % (s, n))


if __name__ == '__main__':
    main()
