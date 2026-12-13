# -*- coding: utf-8 -*-
"""生成 data/school-materials.js：各校官方模板（本机已下载 + 需验证码/登录的官网链接）"""
import io
import json
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ROOT = r'D:\claude\6_保研\06_保研网站'
HERE = os.path.dirname(os.path.abspath(__file__))
LOCAL_JS = os.path.join(ROOT, 'data', 'local-files.js')
DOCS_JS = os.path.join(ROOT, 'data', 'school-docs.js')
OUT_JS = os.path.join(ROOT, 'data', 'school-materials.js')

SPEC = [
    ('apply_form', '申请表 / 报名表', ['申请表', '报名表', '登记表', '申请报名', '申请材料', '模板']),
    ('transcript', '成绩单', ['成绩单', '成绩证明']),
    ('rank', '排名证明', ['排名证明', '成绩排名', '学业排名']),
    ('cet', '英语成绩', ['六级', '四级', '英语', '雅思', '托福']),
    ('rec', '专家推荐信', ['推荐信', '推荐书', '专家推荐']),
    ('ps', '个人陈述 / 自述', ['个人陈述', '个人自述', '研究计划', '研修计划', '自述']),
    ('cv', '个人简历', ['简历']),
    ('political', '思想政治审查表', ['思想政治', '政审', '思想品德', '品德表现', '考核表']),
    ('commit', '诚信 / 复试承诺书', ['承诺书', '诚信']),
    ('id', '身份证 / 学生证', ['身份证', '学生证']),
    ('photo', '证件照', ['照片', '证件照']),
    ('award', '获奖证书', ['获奖', '证书', '奖状']),
    ('research', '科研 / 论文 / 项目', ['论文', '科研', '项目', '成果', '专利', '软著']),
]


PREFIX_LABEL = {
    'apply_form': '申请表 / 报名表', 'transcript': '成绩单', 'rank': '排名证明',
    'cet': '英语成绩', 'rec': '专家推荐信', 'ps': '个人陈述 / 自述', 'cv': '个人简历',
    'political': '思想政治审查表', 'commit': '诚信 / 复试承诺书', 'id': '身份证 / 学生证',
    'photo': '证件照', 'award': '获奖证书', 'research': '科研 / 论文 / 项目',
}


def classify(name):
    n = str(name)
    # 先认我们下载时加的类型前缀（apply_form_xxx.docx 这类）
    m = re.match(r'^([a-z_]+?)_', n)
    if m and m.group(1) in PREFIX_LABEL:
        return m.group(1), PREFIX_LABEL[m.group(1)]
    for key, label, kws in SPEC:
        if any(k in n for k in kws):
            return key, label
    return 'other', '其他材料'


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


def main():
    local = load_js(LOCAL_JS, 'window.LOCAL_FILES = ')
    docs = load_js(DOCS_JS, 'window.SCHOOL_DOCS = ')

    out = {}
    # 1) 本机已下载的官方文件（来自 local-files）
    for school, files in local.items():
        rec = {'templates': [], 'remote': [], 'checklist': []}
        seen = set()
        for f in files:
            key, label = classify(f['name'])
            if key == 'other':
                continue
            if key in seen:
                continue
            seen.add(key)
            rec['templates'].append({
                'type': key, 'typeName': label, 'name': f['name'],
                'path': f['path'], 'size': f.get('size', 0),
            })
            if re.search(r'材料清单|申请材料|所需材料|材料目录', f['name']):
                rec['checklist'].append({'name': f['name'], 'path': f['path']})
        if rec['templates'] or rec['checklist']:
            out[school] = rec

    # 2) 通知里「需验证码/登录」的远程附件
    for school, items in docs.items():
        rec = out.setdefault(school, {'templates': [], 'remote': [], 'checklist': []})
        for d in items:
            for a in d.get('remote_attachments', []) or []:
                key, label = classify(a.get('name', ''))
                if key == 'other':
                    continue
                if any(x['url'] == a['url'] for x in rec['remote']):
                    continue
                nm = a.get('name', '') or ''
                cm = re.search(r'([\u4e00-\u9fa5]{2,14}(?:学院|学部|研究院|学系))', nm)
                rec['remote'].append({
                    'type': key, 'typeName': label, 'name': nm,
                    'college': cm.group(1) if cm else '',
                    'url': a['url'], 'reason': a.get('reason', ''), 'remote': True,
                    'sourceTitle': d.get('title', ''), 'sourceUrl': d.get('url', ''),
                })
        if not rec['templates'] and not rec['remote'] and not rec['checklist']:
            out.pop(school, None)

    # 3) 子智能体核实的「需验证码/需人工」候选
    supp_path = os.path.join(HERE, 'template_remote_supplement.json')
    if os.path.exists(supp_path):
        try:
            supp = json.load(open(supp_path, encoding='utf-8'))
        except Exception:
            supp = {}
        for school, lst in supp.items():
            rec = out.setdefault(school, {'templates': [], 'remote': [], 'checklist': []})
            have = {(x.get('url') or '') for x in rec['remote']}
            for it in lst:
                if it.get('url') in have:
                    continue
                rec['remote'].append({
                    'type': it.get('type', 'other'), 'typeName': it.get('typeName', '其他'),
                    'name': it.get('name', ''), 'displayName': it.get('name', ''),
                    'url': it.get('url', ''), 'reason': it.get('reason', '需人工确认'),
                    'note': it.get('note', ''), 'remote': True,
                })
            if not rec['templates'] and not rec['remote'] and not rec['checklist']:
                out.pop(school, None)

    with open(OUT_JS, 'w', encoding='utf-8') as f:
        f.write('// 各校官方模板：本机已下载 + 需验证码/登录的官网链接（build_school_materials.py，2026-11-03）\n')
        f.write('window.SCHOOL_MATERIALS = ' + json.dumps(out, ensure_ascii=False, indent=1) + ';\n')

    loc = sum(len(v['templates']) for v in out.values())
    rem = sum(len(v['remote']) for v in out.values())
    print('覆盖学校: %d | 本机模板 %d 个 | 远程模板链接 %d 个' % (len(out), loc, rem))
    for s, v in sorted(out.items(), key=lambda x: -(len(x[1]['templates']) + len(x[1]['remote'])))[:8]:
        print('  %-12s 本地 %d / 远程 %d' % (s, len(v['templates']), len(v['remote'])))
    print('\n人大:', json.dumps(out.get('中国人民大学', {}), ensure_ascii=False)[:400])


if __name__ == '__main__':
    main()
