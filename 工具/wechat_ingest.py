# -*- coding: utf-8 -*-
"""微信文件归位：扫描微信「文件传输助手」下载目录，把你从手机发来的材料
按「学校 + 材料类型」自动归档到 院校/<学校名>/02_提交材料/。

用法：
  双击 微信归位.bat            → 先预览会怎么移动，确认后执行
  python 工具/wechat_ingest.py --apply   → 直接执行
  python 工具/wechat_ingest.py --days 7  → 只看最近 7 天收到的文件

识别不了学校的文件会放到 院校/_待归档/，你手动拖一下即可。
"""
import io
import json
import os
import re
import shutil
import sys
import time

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

ROOT = r'D:\claude\6_保研\06_保研网站'
LOG = os.path.join(ROOT, '工具', 'wechat_ingest_log.json')
PENDING = os.path.join(ROOT, '院校', '_待归档')

SCHOOLS = [
    '清华大学', '北京大学', '中国人民大学', '北京航空航天大学', '北京理工大学', '中国农业大学',
    '北京师范大学', '中央民族大学', '南开大学', '天津大学', '大连理工大学', '东北大学', '吉林大学',
    '哈尔滨工业大学', '复旦大学', '同济大学', '上海交通大学', '华东师范大学', '南京大学', '东南大学',
    '浙江大学', '中国科学技术大学', '厦门大学', '山东大学', '中国海洋大学', '武汉大学', '华中科技大学',
    '中南大学', '湖南大学', '国防科技大学', '中山大学', '华南理工大学', '四川大学', '电子科技大学',
    '重庆大学', '西安交通大学', '西北工业大学', '西北农林科技大学', '兰州大学', '中国科学院大学',
    '中国社会科学院大学', '中国政法大学', '中央财经大学', '湖南师范大学', '湘潭大学',
    '华中师范大学', '南京师范大学', '华南师范大学', '陕西师范大学', '东北师范大学', '西南大学',
    '首都师范大学', '江南大学', '浙江师范大学', '曲阜师范大学',
]

ALIAS = {
    '人大': '中国人民大学', '北大': '北京大学', '清华': '清华大学', '北航': '北京航空航天大学',
    '北理': '北京理工大学', '北师大': '北京师范大学', '民大': '中央民族大学', '农大': '中国农业大学',
    '国防科大': '国防科技大学', '中南': '中南大学', '湖大': '湖南大学', '湖师大': '湖南师范大学',
    '湖南师大': '湖南师范大学', '华东师大': '华东师范大学', '华中师大': '华中师范大学',
    '复旦': '复旦大学', '上交': '上海交通大学', '浙大': '浙江大学', '南大': '南京大学',
    '东南': '东南大学', '天大': '天津大学', '南开': '南开大学', '吉大': '吉林大学',
    '哈工大': '哈尔滨工业大学', '西交': '西安交通大学', '西工大': '西北工业大学',
    '电子科大': '电子科技大学', '重大': '重庆大学', '山大': '山东大学', '武大': '武汉大学',
    '华科': '华中科技大学', '华中科技': '华中科技大学', '华南理工': '华南理工大学',
    '厦大': '厦门大学', '同济': '同济大学', '中科大': '中国科学技术大学',
    '国科大': '中国科学院大学', '社科大': '中国社会科学院大学', '央财': '中央财经大学',
    '政法': '中国政法大学', '大工': '大连理工大学', '兰大': '兰州大学', '海大': '中国海洋大学',
    '华中师范': '华中师范大学', '南京师范': '南京师范大学', '华南师范': '华南师范大学',
    '陕西师范': '陕西师范大学', '东北师范': '东北师范大学', '西南大学': '西南大学',
    '首师大': '首都师范大学', '江南大学': '江南大学', '浙师大': '浙江师范大学',
}

MATERIALS = [
    ('apply_form', ['申请表', '报名表', '登记表', '报名登记']),
    ('rec', ['推荐信', '推荐书', '专家推荐']),
    ('ps', ['个人陈述', '个人自述', '研究计划', '研修计划', '自述']),
    ('transcript', ['成绩单', '成绩证明']),
    ('rank', ['排名证明', '成绩排名', '学业排名']),
    ('commit', ['承诺书', '诚信']),
    ('political', ['思想政治', '政审', '思想品德', '品德表现', '考核表']),
    ('cv', ['简历']),
    ('cet', ['六级', '四级', '英语', '雅思', '托福']),
    ('id', ['身份证', '学生证']),
    ('photo', ['照片', '证件照']),
    ('award', ['获奖', '证书', '奖状']),
    ('research', ['论文', '科研', '项目', '专利', '软著']),
]

EXTS = ('.doc', '.docx', '.pdf', '.xls', '.xlsx', '.ppt', '.pptx', '.zip', '.rar',
        '.jpg', '.jpeg', '.png', '.txt')


def candidate_dirs():
    home = os.path.expanduser('~')
    out = []
    env = os.environ.get('WEIX_SRC')
    if env:
        for d in env.split(';'):
            if os.path.isdir(d):
                out.append(d)
        return out
    # 微信 4.x
    for base in [os.path.join(home, 'Documents', 'xwechat_files'),
                 os.path.join(home, 'Documents', 'WeChat Files'),
                 os.path.join(home, 'OneDrive', 'Documents', 'WeChat Files')]:
        if not os.path.isdir(base):
            continue
        for wxid in os.listdir(base):
            for sub in ['msg/file', 'FileStorage/File', 'FileStorage']:
                p = os.path.join(base, wxid, *sub.split('/'))
                if os.path.isdir(p):
                    out.append(p)
    return out


def pick_school(name):
    # 先精确/简称匹配（长名字优先，避免「华中师大」被「华中」误伤）
    for full in sorted(SCHOOLS, key=len, reverse=True):
        if full in name:
            return full
    for alias, full in sorted(ALIAS.items(), key=lambda x: len(x[0]), reverse=True):
        if alias in name:
            return full
    return None


def pick_material(name):
    for key, kws in MATERIALS:
        if any(k in name for k in kws):
            return key
    return None


def load_log():
    try:
        return json.load(open(LOG, encoding='utf-8'))
    except Exception:
        return {'done': []}


def save_log(log):
    json.dump(log, open(LOG, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def collect(days):
    dirs = candidate_dirs()
    if not dirs:
        print('没找到微信文件目录。可以设置环境变量 WEIX_SRC 指向你的微信文件保存目录。')
        return [], []
    cutoff = time.time() - days * 86400
    files = []
    for d in dirs:
        for cur, _sub, names in os.walk(d):
            for n in names:
                if not n.lower().endswith(EXTS):
                    continue
                p = os.path.join(cur, n)
                try:
                    if os.path.getmtime(p) < cutoff:
                        continue
                except OSError:
                    continue
                files.append(p)
    return files, dirs


def main():
    days = 3
    apply_now = '--apply' in sys.argv
    for i, a in enumerate(sys.argv):
        if a == '--days' and i + 1 < len(sys.argv):
            days = int(sys.argv[i + 1])

    files, dirs = collect(days)
    print('扫描目录：%d 个；近 %d 天文件：%d 个' % (len(dirs), days, len(files)))
    if not files:
        return

    log = load_log()
    done = set(log.get('done', []))
    plan = []
    for p in files:
        name = os.path.basename(p)
        if p in done:
            continue
        school = pick_school(name)
        mat = pick_material(name)
        if school:
            target_dir = os.path.join(ROOT, '院校', school, '02_提交材料')
        else:
            target_dir = PENDING
        new_name = (mat + '_' + name) if (mat and school and not name.startswith(mat + '_')) else name
        target = os.path.join(target_dir, new_name)
        plan.append((p, target, school, mat))

    if not plan:
        print('没有需要归位的新文件。')
        return

    print('\n计划移动 %d 个文件：' % len(plan))
    for src, dst, school, mat in plan:
        rel = os.path.relpath(dst, ROOT).replace('\\', '/')
        print('  %s' % os.path.basename(src))
        print('    → %s  %s' % (rel, '' if school else '（未识别学校，放待归档）'))

    if not apply_now:
        ans = input('\n确认移动？(y/N) ').strip().lower()
        if ans not in ('y', 'yes'):
            print('已取消，没有移动任何文件。')
            return

    moved = 0
    for src, dst, school, mat in plan:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        try:
            if os.path.exists(dst):
                stem, ext = os.path.splitext(dst)
                dst = stem + '_' + time.strftime('%H%M%S') + ext
            shutil.move(src, dst)
            log.setdefault('done', []).append(src)
            moved += 1
        except Exception as e:
            print('  移动失败:', os.path.basename(src), str(e)[:60])
    save_log(log)
    print('\n完成：移动 %d 个文件。' % moved)
    print('识别不了的可在 院校\\_待归档\\ 里手动拖到对应学校。')


if __name__ == '__main__':
    main()
