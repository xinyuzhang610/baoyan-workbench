# -*- coding: utf-8 -*-
"""生成「手机版·保研工作台.html」（需先运行 node 工具/_dump_data.js）"""
import json, os, sys
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass
ROOT = r'D:\claude\6_保研\06_保研网站'
DATA = os.path.join(ROOT, '工具', '_data.json')
TPL = os.path.join(ROOT, '工具', 'mobile_template.html')
OUT = os.path.join(ROOT, '发送到手机', '手机版·保研工作台.html')
YEARS = (2025, 2026, 2027)

def main():
    raw = json.load(open(DATA, encoding='utf-8'))
    docs = {}
    for school, items in (raw.get('docs') or {}).items():
        keep = []
        for d in items:
            if (d.get('year') or 0) not in YEARS:
                continue
            keep.append({'title': d.get('title',''), 'url': d.get('url',''), 'year': d.get('year'),
                         'published': d.get('published',''), 'stage': d.get('stage',''),
                         'remote': [{'name': a.get('name',''), 'url': a.get('url',''), 'reason': a.get('reason','')}
                                    for a in (d.get('remote_attachments') or [])]})
        if keep:
            docs[school] = keep
    dept = [d for d in (raw.get('deptNotices') or []) if (d.get('year') or 0) >= 2026]
    camps = {}
    for s, lst in (raw.get('camps') or {}).items():
        rows = [{'title': c.get('title'), 'url': c.get('url'), 'year': c.get('year'),
                 'college': c.get('college'), 'field': c.get('field'),
                 'stage': c.get('stage','夏令营'), 'note': c.get('note','')}
                for c in lst if (c.get('year') or 0) >= 2025]
        if rows:
            camps[s] = rows
    payload = {
        'generated': __import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M'),
        'cycle': ((raw.get('config') or {}).get('cycle') or {}).get('label',''),
        'events': raw.get('events') or [],
        'updates': raw.get('updates') or {},
        'docs': docs, 'dept': dept, 'camps': camps,
        'mats': raw.get('materials') or {},
        'tstatus': (raw.get('templateStatus') or {}).get('schools', {}),
        'links': raw.get('links') or {},
    }
    tpl = open(TPL, encoding='utf-8').read()
    html = tpl.replace('/*__DATA__*/', json.dumps(payload, ensure_ascii=False))
    open(OUT, 'w', encoding='utf-8').write(html)
    print('已生成：%s（%.0f KB）' % (OUT, os.path.getsize(OUT)/1024))
    print('学校 %d / 校级通知 %d / 院系通知 %d / 时间线 %d / 模板 %d 校' % (
        len(docs), sum(len(v) for v in docs.values()), len(dept), len(payload['events']), len(payload['mats'])))

if __name__ == '__main__':
    main()
