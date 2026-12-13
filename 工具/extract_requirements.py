# -*- coding: utf-8 -*-
"""从各校「推免办法 / 预报名 / 复试」通知正文里抽取「材料要求」段落，生成 data/school-requirements.js"""
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_notices as FN

ROOT = r'D:\claude\6_保研\06_保研网站'
DOCS_JS = os.path.join(ROOT, 'data', 'school-docs.js')
OUT_JS = os.path.join(ROOT, 'data', 'school-requirements.js')

PRIORITY = ['清华大学', '北京大学', '中国人民大学', '北京航空航天大学', '北京理工大学',
            '中国农业大学', '北京师范大学', '中央民族大学', '国防科技大学', '中南大学',
            '湖南大学', '华东师范大学', '华中师范大学', '湖南师范大学']

MAT_KW = re.compile(r'材料|提交|提供|携带|附件|清单|申请表|推荐信|成绩单|个人陈述|承诺书|审查表')
STAGE_KW = re.compile(r'推免|免试|预报名|复试|综合考核|夏令营|暑期学校')

# 与 data/materials-spec.js 对齐的材料类型关键词（用于把要求句子归到材料行）
SPEC_KW = [
    ('apply_form', ['申请表', '报名表', '登记表', '申请报名']),
    ('transcript', ['成绩单', '成绩证明']),
    ('rank', ['排名证明', '学业排名', '成绩排名', '专业排名']),
    ('cet', ['外语水平', '英语水平', '六级', '四级', '雅思', '托福', 'CET']),
    ('rec', ['推荐信', '推荐书', '专家推荐']),
    ('ps', ['个人陈述', '个人自述', '研究计划', '研修计划', '自述']),
    ('cv', ['个人简历', '简历']),
    ('political', ['思想政治', '政审', '思想品德', '品德表现', '考核表']),
    ('commit', ['承诺书', '诚信']),
    ('id', ['身份证', '学生证']),
    ('photo', ['照片', '证件照']),
    ('award', ['获奖', '证书', '奖状', '竞赛']),
    ('research', ['论文', '科研', '成果', '专利', '软著', '出版物']),
]


def types_of(text):
    t = str(text)
    hits = []
    for key, kws in SPEC_KW:
        if any(k in t for k in kws):
            hits.append(key)
    return hits or ['other']

TAG = re.compile(r'<(script|style)[^>]*>.*?</\1>', re.S | re.I)


def html_to_paras(html):
    html = TAG.sub('', html)
    html = re.sub(r'<br\s*/?>', '\n', html, flags=re.I)
    html = re.sub(r'</(?:p|div|li|tr|h\d|td)>', '\n', html, flags=re.I)
    text = re.sub(r'<[^>]+>', '', html)
    text = (text.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&lt;', '<')
            .replace('&gt;', '>').replace('&quot;', '"').replace('&#39;', "'"))
    text = re.sub(r'&[a-zA-Z#0-9]+;', ' ', text)
    lines = [re.sub(r'\s+', ' ', x).strip() for x in text.split('\n')]
    return [x for x in lines if len(x) >= 6]


def extract_items(paras):
    """先定位含「材料」的段落，再抓其后的 ①②③ / 1. 2. 3. 列表
    若没有明确列表，则返回含材料的句子（最多 6 句）。"""
    idx = None
    for i, p in enumerate(paras):
        if re.search(r'(提交|提供|须|需).{0,12}材料|材料.{0,6}(清单|要求|如下|包括)', p):
            idx = i
            break
    if idx is None:
        for i, p in enumerate(paras):
            if '材料' in p and len(p) < 200:
                idx = i
                break
    if idx is None:
        return []

    items = []
    circle = re.compile(r'[①②③④⑤⑥⑦⑧⑨⑩]')
    for p in paras[idx: idx + 12]:
        if not MAT_KW.search(p) and not re.match(r'^[（(]?\d+[.、）)]', p):
            if items:
                break
            continue
        # 段落里带圈号或数字编号，拆成条目
        if circle.search(p):
            parts = [s.strip() for s in circle.split(p) if s.strip()]
            items.extend(parts[:8])
        elif re.match(r'^[（(]?\d+[.、）)]', p):
            items.append(re.sub(r'^[（(]?\d+[.、）)]\s*', '', p))
        else:
            # 按句号切
            for s in re.split(r'[；;。]', p):
                s = s.strip()
                if s and MAT_KW.search(s):
                    items.append(s)
        if len(items) >= 8:
            break
    # 清洗
    out = []
    for it in items:
        it = re.sub(r'^[（(]?\d+[.、）)]\s*', '', it).strip(' 、，,；;')
        if 4 <= len(it) <= 160:
            out.append(it)
    return out[:8]


def load_docs():
    src = open(DOCS_JS, encoding='utf-8').read()
    i = src.index('window.SCHOOL_DOCS = ') + len('window.SCHOOL_DOCS = ')
    return json.loads(src[i:src.rindex('};') + 1])


def main():
    docs = load_docs()
    out = {}
    for school in PRIORITY:
        items = docs.get(school) or []
        cand = [d for d in items
                if STAGE_KW.search(d.get('title', '')) and (d.get('year') or 0) >= 2026]
        if not cand:
            cand = items[:2]
        records = []
        for d in cand[:3]:
            try:
                html, final = FN.fetch(d['url'], timeout=25)
            except Exception as e:
                print('[%s] 抓取失败 %s' % (school, str(e)[:40]))
                continue
            paras = html_to_paras(html)
            got = extract_items(paras)
            if got:
                records.append({
                    'title': d.get('title', ''),
                    'url': d.get('url'),
                    'year': d.get('year'),
                    'stage': d.get('stage', ''),
                    'items': [{'text': x, 'types': types_of(x)} for x in got],
                })
        if records:
            out[school] = records
            print('[%s] 提取到 %d 条通知的材料要求' % (school, len(records)))
        else:
            print('[%s] 未提取到（正文可能是图片/附件）' % school)

    with open(OUT_JS, 'w', encoding='utf-8') as f:
        f.write('// 各校通知原文里的材料要求摘录（extract_requirements.py 生成，2026-11-03）\n')
        f.write('// 数据来自通知正文自动抽取，最终以该校当年通知/附件为准\n')
        f.write('window.SCHOOL_REQUIREMENTS = ' + json.dumps(out, ensure_ascii=False, indent=1) + ';\n')

    n = sum(len(v) for v in out.values())
    print('\n完成：%d 所学校 / %d 条通知的材料要求' % (len(out), n))
    sample = out.get('中国人民大学')
    if sample:
        print('\n人大样例:', json.dumps(sample[0]['items'][:5], ensure_ascii=False))


if __name__ == '__main__':
    main()
