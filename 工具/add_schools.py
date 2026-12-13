# -*- coding: utf-8 -*-
"""给指定学校补抓通知与附件，合并进 data/school-docs.js，然后重新分类/生成清单。

用法：python add_schools.py            # 使用下方 TARGETS
"""
import io
import json
import os
import sys

# 注意：不要在这里包 sys.stdout —— 被导入的 fetch_notices / harvest_attachments 会各自包装一次，
# 双重包装会触发 "I/O operation on closed file"。编码统一靠 PYTHONIOENCODING=utf-8。
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fetch_notices as FN          # 复用列表抓取
import harvest_attachments as HA    # 复用附件下载

ROOT = r'D:\claude\6_保研\06_保研网站'
DOCS_JS = os.path.join(ROOT, 'data', 'school-docs.js')

# 需要补抓的学校 -> 通知列表页（顺序即优先级，逐个尝试直到抓到条目）
# 来源：逐站 web_fetch 核实（2026-11-03）
TARGETS = {
    '清华大学': ['https://yz.tsinghua.edu.cn/zsxx/sszs/tjms.htm'],
    '北京大学': ['https://admission.pku.edu.cn/tzgg/index.htm',
             'https://admission.pku.edu.cn/xly/index.htm'],
    '中国人民大学': ['https://pgs.ruc.edu.cn/sszs/tjms.htm'],
    '北京理工大学': ['https://grd.bit.edu.cn/zsgz/ssyjs/gzzd_ss/index.htm'],
    '北京师范大学': ['https://yz.bnu.edu.cn/list/master_board'],
    '国防科技大学': ['https://yjszs.nudt.edu.cn/pubweb/homePageList/generalCollectionPage.view?keyId=2'],
    '华中师范大学': ['https://gs.ccnu.edu.cn/zsgz/ssyjs.htm'],
}


def load_docs():
    src = open(DOCS_JS, encoding='utf-8').read()
    i = src.index('window.SCHOOL_DOCS = ') + len('window.SCHOOL_DOCS = ')
    return json.loads(src[i:src.rindex('};') + 1])


def save_docs(docs):
    with open(DOCS_JS, 'w', encoding='utf-8') as f:
        f.write('// 各校历年推免/夏令营通知（自动抓取 2026-11-03；year=通知年度，published=发布日期，stage=阶段）\n')
        f.write('window.SCHOOL_DOCS = ' + json.dumps(docs, ensure_ascii=False, indent=1) + ';\n')


def main():
    if not TARGETS:
        print('TARGETS 为空，请先填写 学校 -> 列表页列表')
        return
    docs = load_docs()
    for school, urls in TARGETS.items():
        print('\n[%s] 抓取…' % school)
        items = FN.collect(school, urls)
        items = [i for i in items if i.get('year') and i['year'] >= 2023]
        if not items:
            print('  未抓到条目')
            continue
        old = docs.get(school, [])
        old_urls = {x['url'] for x in old}
        old_titles = {x.get('title', '') for x in old}
        add = [x for x in items if x['url'] not in old_urls and x.get('title') not in old_titles]
        print('  抓到 %d 条，新增 %d 条' % (len(items), len(add)))
        docs[school] = old + add
        # 附件：对新条目里的 2026+ 通知抓附件
        dest_root = os.path.join(ROOT, '院校', school, '01_官方文件')
        os.makedirs(dest_root, exist_ok=True)
        for it in add:
            if (it.get('year') or 0) >= 2026:
                try:
                    HA._one(school, it, dest_root, docs)
                except Exception as e:
                    print('  附件失败:', str(e)[:70])
    save_docs(docs)
    n = sum(len(v) for v in docs.values())
    print('\n合并完成：%d 校 / %d 条通知' % (len(docs), n))


if __name__ == '__main__':
    main()
