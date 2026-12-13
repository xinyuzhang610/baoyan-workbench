# -*- coding: utf-8 -*-
"""全量审计：每所学校的通知页里到底有没有附件、本机下没下来、需不需要验证码。

对每所学校取 2026 年及以后的通知（最多 4 条），逐页找附件链接：
  - 能下的 → 下载进 院校/<校>/01_官方文件/<年>_<标题>/
  - 下不了的（验证码/登录）→ 记 remote_attachments
输出 data/template-status.js 供页面展示，并刷新 school-materials.js
"""
import io
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_notices as FN
import harvest_attachments as HA
import harvest_templates as HT

try:
    if (getattr(sys.stdout, 'encoding', '') or '').lower().replace('-', '') != 'utf8':
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if (getattr(sys.stderr, 'encoding', '') or '').lower().replace('-', '') != 'utf8':
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

ROOT = r'D:\claude\6_保研\06_保研网站'
DOCS_JS = os.path.join(ROOT, 'data', 'school-docs.js')
OUT_JS = os.path.join(ROOT, 'data', 'template-status.js')

MAX_NOTICE = 4


def load_docs():
    src = open(DOCS_JS, encoding='utf-8').read()
    i = src.index('window.SCHOOL_DOCS = ') + len('window.SCHOOL_DOCS = ')
    return json.loads(src[i:src.rindex('};') + 1])


def main():
    docs = load_docs()
    status = {}
    total_new = 0

    for school in sorted(docs):
        items = [d for d in docs[school] if (d.get('year') or 0) >= 2026]
        if not items:
            status[school] = {'state': '无近两年通知', 'local': 0, 'remote': 0, 'links': 0}
            continue
        dest_root = os.path.join(ROOT, '院校', school, '01_官方文件')
        os.makedirs(dest_root, exist_ok=True)
        local_n = sum(len(d.get('attachments', []) or []) for d in items)
        remote_n = sum(len(d.get('remote_attachments', []) or []) for d in items)
        links_seen = 0
        new_dl = 0

        for notice in items[:MAX_NOTICE]:
            try:
                html, final = FN.fetch(notice['url'], timeout=25)
            except Exception:
                continue
            links = HT.attach_links2(html, final)
            links_seen += len(links)
            if not links:
                continue
            year = notice.get('year') or '未标年份'
            safe = re.sub(r'[\\/:*?"<>|\s]+', '_', notice['title'])[:24].strip('._ ')
            dest = os.path.join(dest_root, '%s_%s' % (year, safe))
            os.makedirs(dest, exist_ok=True)
            have = {a['name'] for a in (notice.get('attachments') or [])}
            rem = {a['url'] for a in (notice.get('remote_attachments') or [])}
            for k, (text, url) in enumerate(links[:8]):
                try:
                    data, headers, _ = HA.fetch(url, referer=final)
                except Exception:
                    continue
                if not HA.valid(data, text):
                    snippet = data.decode('utf-8', 'replace')[:2500]
                    if re.search(r'验证码|captcha|codeimg|请登录|登录后', snippet, re.I):
                        if url not in rem:
                            reason = '需验证码' if re.search(r'验证码|captcha|codeimg', snippet, re.I) else '需登录'
                            cm = re.search(r'([\u4e00-\u9fa5]{2,14}(?:学院|学部|研究院|学系))', text)
                            notice.setdefault('remote_attachments', []).append({
                                'name': text or os.path.basename(url), 'url': url, 'reason': reason,
                                'college': cm.group(1) if cm else '',
                            })
                            rem.add(url)
                            remote_n += 1
                    continue
                name = HA.build_name(text, url, headers.get('Content-Type', ''), data, k, notice['title'])
                name = re.sub(r'[\\/:*?"<>|]+', '_', name).strip().rstrip('. ')
                if len(name) > 70:
                    stem, ext = os.path.splitext(name)
                    name = stem[:60] + ext
                if name in have:
                    continue
                target = os.path.join(dest, name)
                if os.path.exists(target) and os.path.getsize(target) == len(data):
                    have.add(name)
                    continue
                with open(target, 'wb') as f:
                    f.write(data)
                notice.setdefault('attachments', []).append({
                    'name': name, 'local': os.path.relpath(target, ROOT).replace('\\', '/'), 'size': len(data)
                })
                have.add(name)
                local_n += 1
                new_dl += 1
                total_new += 1
            time.sleep(0.1)

        if local_n:
            st = '已同步（本机 %d）' % local_n if not remote_n else '部分需验证码'
        elif remote_n:
            st = '需验证码（%d）' % remote_n
        elif links_seen:
            st = '有附件但下载失败'
        else:
            st = '通知页无附件'
        status[school] = {'state': st, 'local': local_n, 'remote': remote_n,
                          'links': links_seen, 'notices': len(items)}
        print('[%-12s] %-16s 本机 %d / 远程 %d / 链接 %d（本次新增 %d）'
              % (school, st, local_n, remote_n, links_seen, new_dl))

    with open(DOCS_JS, 'w', encoding='utf-8') as f:
        f.write('// 各校历年推免/夏令营通知（自动抓取 2026-11-03；year=通知年度，published=发布日期，stage=阶段）\n')
        f.write('window.SCHOOL_DOCS = ' + json.dumps(docs, ensure_ascii=False, indent=1) + ';\n')

    summary = {}
    for s, v in status.items():
        summary[v['state'].split('（')[0]] = summary.get(v['state'].split('（')[0], 0) + 1
    with open(OUT_JS, 'w', encoding='utf-8') as f:
        f.write('// 模板同步审计结果（audit_templates.py，2026-11-03）\n')
        f.write('window.TEMPLATE_STATUS = ' + json.dumps({
            'auditedAt': time.strftime('%Y-%m-%d %H:%M'),
            'schools': status, 'summary': summary,
        }, ensure_ascii=False, indent=1) + ';\n')

    print('\n审计完成：%d 所学校，本次新下载附件 %d 个' % (len(status), total_new))
    print('状态汇总：', summary)


if __name__ == '__main__':
    main()
