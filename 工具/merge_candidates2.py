# -*- coding: utf-8 -*-
import json, os, re, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harvest_attachments as HA
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass
ROOT = r'D:\claude\6_保研\06_保研网站'
CAND = os.path.join(ROOT, '工具', 'template_candidates.json')
DOCS_JS = os.path.join(ROOT, 'data', 'school-docs.js')
SUPP = os.path.join(ROOT, '工具', 'template_remote_supplement.json')
TYPE_MAP = {'申请表 / 报名表':'apply_form','申请表':'apply_form','报名表':'apply_form','专家推荐信':'rec',
            '个人陈述 / 自述':'ps','个人陈述':'ps','成绩单':'transcript','专业排名证明':'rank',
            '承诺书':'commit','思想政治审查表':'political','其他':'other'}
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
MAGIC = [(b'%PDF','.pdf'),(b'PK\x03\x04','.zip'),(b'\xd0\xcf\x11\xe0','.doc'),(b'Rar!','.rar')]

def fetch(url, referer=None):
    h = {'User-Agent':UA,'Accept':'*/*','Accept-Language':'zh-CN,zh;q=0.9','Accept-Encoding':'identity'}
    if referer: h['Referer'] = referer
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read(), dict(r.headers)

def fix_ext(name, data):
    stem, ext = os.path.splitext(name)
    for magic, want in MAGIC:
        if data.startswith(magic):
            if want == '.zip':
                if data[4:8] == b'word': want = '.docx'
                elif data[4:8] == b'xl/': want = '.xlsx'
                elif data[4:8] == b'ppt/': want = '.pptx'
                else: want = '.zip'
            if ext.lower() not in ('.pdf','.docx','.xlsx','.pptx','.zip','.doc'):
                return stem + want
            return name
    return name if ext else stem + '.bin'

def load_docs():
    src = open(DOCS_JS, encoding='utf-8').read()
    i = src.index('window.SCHOOL_DOCS = ') + len('window.SCHOOL_DOCS = ')
    return json.loads(src[i:src.rindex('};') + 1])

def main():
    cand = json.load(open(CAND, encoding='utf-8'))
    ok = [c for c in cand if c.get('verified')]
    bad = [c for c in cand if not c.get('verified')]
    saved = failed = 0
    for c in ok:
        school, url = c.get('school'), c.get('url')
        if not school or not url: continue
        dest = os.path.join(ROOT, '院校', school, '01_官方文件', '模板')
        os.makedirs(dest, exist_ok=True)
        base = urllib.parse.unquote(os.path.basename(urllib.parse.urlparse(url).path)) or 'template'
        hint = TYPE_MAP.get(c.get('materialType',''), '')
        if hint and not base.startswith(hint):
            stem, ext = os.path.splitext(base)
            base = hint + '_' + stem[:36] + ext
        ex = os.path.join(dest, base)
        if os.path.exists(ex) and os.path.getsize(ex) > 300: continue
        host = '{0.scheme}://{0.netloc}/'.format(urllib.parse.urlparse(url))
        url_enc = urllib.parse.quote(url, safe=':/?&=#%')
        src = c.get('source') or ''
        refs = [urllib.parse.quote(src, safe=':/?&=#%') if src else None, host, None]
        data = None
        for ref in refs:
            try:
                data, _h = fetch(url_enc, referer=ref); break
            except Exception:
                continue
        if data is None:
            failed += 1
            print('  下载失败 %-10s %s' % (school, (c.get('title') or '')[:28]))
            c['verified'] = False; c['note'] = (c.get('note') or '') + '（下载失败，需人工）'; bad.append(c); continue
        if not HA.valid(data, base):
            failed += 1
            print('  非文件 %-10s %s' % (school, base[:32]))
            c['verified'] = False; c['note'] = (c.get('note') or '') + '（返回网页而非文件，需人工在浏览器下载）'; bad.append(c); continue
        base = re.sub(r'[\\/:*?"<>|]+', '_', fix_ext(base, data))
        with open(os.path.join(dest, base),'wb') as f: f.write(data)
        saved += 1
        print('  [%s] %s (%d KB)' % (school, base[:42], len(data)//1024))
        time.sleep(0.12)
    supp = {}
    for c in bad:
        school = c.get('school')
        if not school: continue
        note = c.get('note') or ''
        reason = '需验证码' if '验证码' in note else '需人工确认'
        supp.setdefault(school, []).append({'type': TYPE_MAP.get(c.get('materialType',''),'other'),
            'typeName': c.get('materialType','其他'), 'name': (c.get('title') or '官网下载')[:60],
            'url': c.get('url') or '', 'reason': reason, 'note': note, 'remote': True})
    json.dump(supp, open(SUPP,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
    docs = load_docs()
    hnu = docs.setdefault('湖南大学', [])
    target = 'https://gra.hnu.edu.cn/info/1075/10560.htm'
    if not any(d.get('url') == target for d in hnu):
        hnu.append({'title':'湖南大学2027年接收推荐免试研究生预报名通知','url':target,'year':2027,
                    'published':'2026-08-28','stage':'预报名','source':'子智能体核实'})
        print('已补：湖南大学 2027 预报名通知')
    with open(DOCS_JS,'w',encoding='utf-8') as f:
        f.write('// 各校历年推免/夏令营通知（自动抓取 2026-11-03；year=通知年度，published=发布日期，stage=阶段）\n')
        f.write('window.SCHOOL_DOCS = ' + json.dumps(docs, ensure_ascii=False, indent=1) + ';\n')
    print('\n下载成功 %d 个，失败 %d 个；远程补充 %d 校 / %d 条' % (saved, failed, len(supp), sum(len(v) for v in supp.values())))

if __name__ == '__main__':
    main()
