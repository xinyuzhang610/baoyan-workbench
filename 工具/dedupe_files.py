# -*- coding: utf-8 -*-
"""附件去重 + 删除假附件 + 修正 school-docs.js 引用"""
import io
import json
import os
import sys
import hashlib

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ROOT = r'D:\claude\6_保研\06_保研网站'
SCH = os.path.join(ROOT, '院校')
DOCS_JS = os.path.join(ROOT, 'data', 'school-docs.js')

SIG = {
    '.pdf': [b'%PDF'], '.docx': [b'PK\x03\x04'], '.xlsx': [b'PK\x03\x04'], '.pptx': [b'PK\x03\x04'],
    '.zip': [b'PK\x03\x04'], '.doc': [b'\xd0\xcf\x11\xe0'], '.xls': [b'\xd0\xcf\x11\xe0'], '.rar': [b'Rar!'],
}

removed_fake, removed_dup = [], []

for school in sorted(os.listdir(SCH)):
    d = os.path.join(SCH, school, '01_官方文件')
    if not os.path.isdir(d):
        continue
    # 1) 删除文件头不符的假文件
    for cur, _, names in os.walk(d):
        for n in names:
            p = os.path.join(cur, n)
            ext = os.path.splitext(n)[1].lower()
            if ext not in SIG:
                continue
            with open(p, 'rb') as f:
                head = f.read(8)
            if not any(head.startswith(s) for s in SIG[ext]):
                os.remove(p)
                removed_fake.append(os.path.relpath(p, ROOT))
    # 2) 同校内按 MD5 去重
    groups = {}
    for cur, _, names in os.walk(d):
        for n in names:
            p = os.path.join(cur, n)
            h = hashlib.md5(open(p, 'rb').read()).hexdigest()
            groups.setdefault(h, []).append(p)
    for h, paths in groups.items():
        if len(paths) < 2:
            continue
        # 保留：文件名更“可读”的（不含 GUID 特征）、路径更短的
        def score(p):
            base = os.path.basename(p)
            guid = 1 if len(os.path.splitext(base)[0]) == 36 and '-' in base else 0
            return (guid, len(p), base)
        paths.sort(key=score)
        keep = paths[0]
        for p in paths[1:]:
            os.remove(p)
            removed_dup.append(os.path.relpath(p, ROOT))

print('删除假附件 %d 个：' % len(removed_fake))
for x in removed_fake:
    print('   ', x)
print('去重删除 %d 个' % len(removed_dup))
for x in removed_dup[:10]:
    print('   ', x)

# 3) 修正 school-docs.js：把指向已删除文件的 local 改成同内容保留文件；找不到则移除该条
src = open(DOCS_JS, encoding='utf-8').read()
i = src.index('window.SCHOOL_DOCS = ') + len('window.SCHOOL_DOCS = ')
docs = json.loads(src[i:src.rindex('};') + 1])

fixed, dropped = 0, 0
for school, items in docs.items():
    d = os.path.join(SCH, school, '01_官方文件')
    # 建立 现存文件 -> size 索引；以及被删文件的 hash 映射
    exist = {}
    for cur, _, names in os.walk(d):
        for n in names:
            p = os.path.join(cur, n)
            exist[os.path.relpath(p, ROOT).replace('\\', '/')] = os.path.getsize(p)
    # 用文件名+大小的近似匹配来修复（附件内容已在去重时保留同名或可读名）
    for it in items:
        new_atts = []
        for a in it.get('attachments', []):
            lp = a['local']
            if lp in exist:
                new_atts.append(a)
                continue
            # 找同名文件
            base = os.path.basename(lp)
            cand = [k for k in exist if os.path.basename(k) == base]
            if len(cand) == 1:
                a2 = dict(a)
                a2['local'] = cand[0]
                new_atts.append(a2)
                fixed += 1
            else:
                # 找同大小且同扩展名
                cand2 = [k for k in exist if k.lower().endswith(os.path.splitext(base)[1].lower())
                         and exist[k] == a.get('size')]
                if len(cand2) == 1:
                    a2 = dict(a)
                    a2['local'] = cand2[0]
                    new_atts.append(a2)
                    fixed += 1
                else:
                    dropped += 1
        if new_atts:
            it['attachments'] = new_atts
        elif 'attachments' in it:
            it.pop('attachments')

with open(DOCS_JS, 'w', encoding='utf-8') as f:
    f.write('// 各校历年推免/夏令营通知（自动抓取，2026-11-03，已去重）\n')
    f.write('window.SCHOOL_DOCS = ' + json.dumps(docs, ensure_ascii=False, indent=1) + ';\n')

n_att = sum(len(d.get('attachments', [])) for v in docs.values() for d in v)
print('\nschool-docs.js 引用修复 %d 条、丢弃 %d 条；剩余附件引用 %d 个' % (fixed, dropped, n_att))
