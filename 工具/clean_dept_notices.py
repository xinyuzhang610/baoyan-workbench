# -*- coding: utf-8 -*-
"""清洗院系通知数据：剔除奖学金/博士/非推免类，清洗标题，重算方向"""
import io
import json
import os
import re
import sys

sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8', errors='replace')
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ROOT = r'D:\claude\6_保研\06_保研网站'
OUT_JS = os.path.join(ROOT, 'data', 'department-notices.js')

MONTH = '一月|二月|三月|四月|五月|六月|七月|八月|九月|十月|十一月|十二月'
DATE_PREFIX = re.compile(r'^\s*(?:\[?\d{4}[-/.]\d{1,2}[-/.]\d{1,2}\]?\s*)?(?:\d{1,2}\s*(?:' + MONTH + r')\s*)?(?:\d{2,4}[-/.]\d{1,2}\s*)?')

DROP = re.compile(
    r'奖学金|助学金|奖励金|优秀学生|标兵|入党|党员|招聘|人才引进|学术报告|讲座|沙龙|'
    r'申请-考核|博士后|'
    r'微专业|辅修|课程表|培养方案|开题|答辩|离校|就业|实习|招聘会'
)

EDU_KW = ['教育技术', '现代教育技术', '教育学', '教育科学', '教育学院', '教育学部', '教育研究院', '教师教育', '课程与教学', '教育信息技术']
CS_KW = ['计算机', '软件', '人工智能', '网络空间', '信息安全', '电子信息', '信息科学', '信息工程', '数据科学', '大数据', '智能科学', '自动化', '通信']


def clean_title(t):
    t = str(t or '')
    t = DATE_PREFIX.sub('', t)
    t = re.sub(r'\[?\d{4}[-/.]\d{1,2}[-/.]\d{1,2}\]?', '', t)
    t = re.sub(r'\s+', ' ', t).strip(' -—·|')
    return t


def field_of(t):
    s = str(t or '')
    if any(k in s for k in EDU_KW):
        return '教育技术学'
    if any(k in s for k in CS_KW):
        return '计算机'
    return '其他'


def main():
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
    data = json.loads(src[start:end])

    kept, dropped = [], []
    for r in data:
        title = clean_title(r.get('title', ''))
        # 去掉「学院名 · 」前缀重复
        t2 = re.sub(r'^[^·]{2,18}·\s*', '', title)
        probe = t2 if len(t2) > 8 else title
        if DROP.search(title):
            dropped.append(title)
            continue
        # 博士类：只有纯博士、且不含硕士/直博/推免信息的才丢
        if '博士' in title and not re.search(r'直博|硕士|推免|免试|推荐免试', title):
            dropped.append(title)
            continue
        stage = r.get('stage')
        # 拟录取公示必须与推免/招生相关
        if stage == '拟录取公示' and not re.search(r'推免|免试|接收|招收|硕士|研究生|录取', title):
            dropped.append(title)
            continue
        if len(probe) < 8:
            dropped.append(title)
            continue
        r['title'] = title
        r['field'] = field_of(title)
        kept.append(r)

    # 去重（同校同 URL / 同校同标题）
    seen_url, seen_title, out = set(), set(), []
    STAGE_ORDER = {'夏令营': 0, '推免办法': 1, '预报名': 2, '复试': 3, '拟录取公示': 4, '其他': 9}
    for r in kept:
        k1 = (r['school'], r['url'])
        k2 = (r['school'], re.sub(r'\s+', '', r['title']))
        if k1 in seen_url or k2 in seen_title:
            continue
        seen_url.add(k1)
        seen_title.add(k2)
        out.append(r)
    out.sort(key=lambda x: (-(x.get('year') or 0), STAGE_ORDER.get(x.get('stage'), 9),
                            x.get('school', ''), x.get('college', '')))

    with open(OUT_JS, 'w', encoding='utf-8') as f:
        f.write('// 院系级通知（校级汇总页 + 学院栏目页自动抽取，已清洗，2026-11-03）\n')
        f.write('// stage: 夏令营 / 推免办法 / 预报名 / 复试 / 拟录取公示 / 其他\n')
        f.write('window.DEPT_NOTICES = ' + json.dumps(out, ensure_ascii=False, indent=1) + ';\n')

    stat_s, stat_g = {}, {}
    for r in out:
        stat_s[r['school']] = stat_s.get(r['school'], 0) + 1
        stat_g[r['stage']] = stat_g.get(r['stage'], 0) + 1
    print('清洗前 %d 条 → 清洗后 %d 条（删除 %d）' % (len(data), len(out), len(dropped)))
    print('阶段:', stat_g)
    for s, n in sorted(stat_s.items(), key=lambda x: -x[1]):
        print('  %-12s %d' % (s, n))
    print('\n删除样例:')
    for t in dropped[:8]:
        print('  -', t[:60])


if __name__ == '__main__':
    main()
