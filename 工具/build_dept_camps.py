# -*- coding: utf-8 -*-
"""从各校校级夏令营/通知栏目自动抽取「院系级夏令营」条目，生成 data/department-camps.js

- 保留已有人工/子智能体整理的条目
- 对每所学校：抓 xly（夏令营）与 notice（通知公告）页面，取标题含「夏令营/暑期学校」的链接
- 同注册域才收（放行各学院子站），推断年份、按关键词判定方向（教育技术学 / 计算机）
"""
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_notices as FN

ROOT = r'D:\claude\6_保研\06_保研网站'
LINKS_JS = os.path.join(ROOT, 'data', 'school-links.js')
DEPT_JS = os.path.join(ROOT, 'data', 'department-camps.js')

EDU_KW = ['教育技术', '现代教育技术', '教育学', '教育科学', '教育学院', '教育学部', '教育研究院', '教师教育', '教育信息', '课程与教学', '师范']
CS_KW = ['计算机', '软件', '人工智能', '网络空间', '信息安全', '电子信息', '信息科学', '信息工程', '数据科学', '大数据', '智能科学', '自动化', '通信']


def load_links():
    src = open(LINKS_JS, encoding='utf-8').read()
    out = {}
    for m in re.finditer(r"'([^']+)'\s*:\s*\{([^{}]*)\}", src, re.S):
        name, body = m.group(1), m.group(2)
        rec = {}
        for k in ('url', 'notice', 'xly'):
            mm = re.search(r"%s:\s*'([^']*)'" % k, body)
            if mm and mm.group(1):
                rec[k] = mm.group(1)
        if rec:
            out[name] = rec
    return out


CURATED = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'curated_camps.json')


def load_existing():
    """解析已有 department-camps.js（JS，不能用 exec）"""
    camps, links = {}, {}
    try:
        src = open(DEPT_JS, encoding='utf-8').read()
        for key, target in (('DEPT_CAMPS', camps), ('DEPT_LINKS', links)):
            marker = 'window.%s = ' % key
            if marker not in src:
                continue
            start = src.index(marker) + len(marker)
            # 从 start 开始括号配平取 JSON
            depth, end = 0, start
            for i in range(start, len(src)):
                ch = src[i]
                if ch == '{':
                    depth += 1
                elif ch == '}':
                    depth -= 1
                    if depth == 0:
                        end = i + 1
                        break
            target.update(json.loads(src[start:end]))
    except Exception as e:
        print('读取已有 data 失败（忽略）：', str(e)[:80])
    return camps, links


def load_curated():
    try:
        with open(CURATED, encoding='utf-8') as f:
            j = json.load(f)
        return j.get('DEPT_CAMPS', {}) or {}, j.get('DEPT_LINKS', {}) or {}
    except Exception as e:
        print('读取 curated_camps.json 失败（忽略）：', str(e)[:80])
        return {}, {}


def field_of(title, college=''):
    t = str(title) + ' ' + str(college)
    if any(k in t for k in EDU_KW):
        return '教育技术学'
    if any(k in t for k in CS_KW):
        return '计算机'
    return None


def college_of(title):
    """从标题里抠出学院名（XX学院/学部/研究院/系/中心）"""
    m = re.search(r'([\u4e00-\u9fa5]{2,14}(?:学院|学部|研究院|研究中心|学系|系))', title)
    if m:
        return m.group(1)
    m = re.search(r'([\u4e00-\u9fa5]{2,10}学院)', title)
    return m.group(1) if m else ''


def main():
    links = load_links()
    camps, dept_links = load_existing()
    c_camps, c_links = load_curated()

    # 先并入人工核实的 curated 数据（优先级最高）
    for school, items in c_camps.items():
        base = camps.setdefault(school, [])
        base_urls = {x.get('url') for x in base}
        for it in items:
            if it.get('url') in base_urls:
                continue
            base.append(it)
            base_urls.add(it.get('url'))
    for school, items in c_links.items():
        base = dept_links.setdefault(school, [])
        base_urls = {x.get('url') for x in base}
        for it in items:
            if it.get('url') in base_urls:
                continue
            base.append(it)
            base_urls.add(it.get('url'))

    added_total = 0

    for school, rec in sorted(links.items()):
        urls = [u for u in (rec.get('xly'), rec.get('notice')) if u]
        if not urls:
            continue
        found = []
        for u in urls:
            try:
                html, final = FN.fetch(u, timeout=25)
            except Exception as e:
                print('[%s] 抓取失败 %s' % (school, str(e)[:50]))
                continue
            for text, link, pub in FN.parse_links(html, final):
                if not re.search(r'夏令营|暑期学校|优秀大学生', text):
                    continue
                if not FN.same_site(link, final):
                    continue
                if re.search(r'\.(?:jpg|png|css|js|zip|rar)$', link, re.I):
                    continue
                # 排除导航/栏目链接
                if re.fullmatch(r'[\s\S]{0,8}', text.strip()):
                    continue
                y = FN.guess_year(text, link)
                if not y:
                    y = FN.guess_year(pub or '', link)
                field = field_of(text)
                found.append({
                    'college': college_of(text) or '（院系）',
                    'field': field,
                    'year': y,
                    'title': text[:110],
                    'url': link,
                    'published': pub or '',
                    'confirmed': True,
                    'source': u,
                })
        # 只留能判定方向、且能判定年份、且不是「汇总页/无法判定学院」的
        found = [f for f in found if f['field'] and f['year']
                 and f['college'] not in ('（院系）', '')
                 and not re.search(r'汇总|夏令营信息|信息一览|通知汇总', f['title'])]
        if not found:
            continue
        # 去重（同 URL / 同标题）
        old = camps.get(school, [])
        old_urls = {x.get('url') for x in old}
        old_titles = {x.get('title') for x in old}
        new = [f for f in found if f['url'] not in old_urls and f['title'] not in old_titles]
        # 同校内按标题去重
        seen = set()
        uniq = []
        for f in new:
            k = re.sub(r'\s+', '', f['title'])
            if k in seen:
                continue
            seen.add(k)
            uniq.append(f)
        uniq = uniq[:20]
        if uniq:
            camps[school] = old + uniq
            added_total += len(uniq)
            print('[%s] 新增院系夏令营 %d 条' % (school, len(uniq)))

    # 排序：年份倒序 → 方向（教育技术学在前）→ 学院
    for school in camps:
        camps[school].sort(key=lambda c: (-(c.get('year') or 0),
                                         0 if c.get('field') == '教育技术学' else 1,
                                         c.get('college') or ''))

    with open(DEPT_JS, 'w', encoding='utf-8') as f:
        f.write('// 院系级夏令营通知（学院发布）。自动抽取 + 人工/子智能体补充，2026-11-03\n')
        f.write('// field 只能是 教育技术学 / 计算机\n')
        f.write('window.DEPT_CAMPS = ' + json.dumps(camps, ensure_ascii=False, indent=1) + ';\n')
        f.write('window.DEPT_LINKS = ' + json.dumps(dept_links, ensure_ascii=False, indent=1) + ';\n')

    total = sum(len(v) for v in camps.values())
    print('\n完成：%d 所学校 / %d 条院系夏令营（本次新增 %d）' % (len(camps), total, added_total))


if __name__ == '__main__':
    main()
