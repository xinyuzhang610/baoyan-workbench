# -*- coding: utf-8 -*-
"""创建每所院校的本地工作区文件夹，并生成 downloads.js"""
import io, sys, os, json, datetime, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

ROOT = r'D:\claude\6_保研\06_保研网站'
SUB = ['01_官方文件', '02_提交材料', '03_面试与复试']

with open(os.path.join(ROOT, 'data', 'schools.json'), encoding='utf-8') as f:
    schools = json.load(f)

base = os.path.join(ROOT, '院校')
os.makedirs(base, exist_ok=True)
created = 0
for s in schools:
    for sub in SUB:
        p = os.path.join(base, s['name'], sub)
        if not os.path.isdir(p):
            os.makedirs(p)
            created += 1

readme = os.path.join(base, 'README.md')
with open(readme, 'w', encoding='utf-8') as f:
    f.write('''# 院校工作区

每所学校一个文件夹，结构固定：

```
<学校名>/
├── 01_官方文件/    下载到的通知、章程、专业目录、附件（原样保存，注明日期）
├── 02_提交材料/    为该学校准备的申请表、个人陈述、推荐信、盖章扫描件（网站「材料窗口」上传到这里）
└── 03_面试与复试/  复试准备：自我介绍稿、常见问题、导师信息、面试记录
```

## 命名建议

- 官方文件：`2027_研究生院_推免章程_20260905.html`
- 提交材料：`01_申请表_XX大学_20270610.docx`、`02_成绩单_教务处盖章.pdf`
- 复试：`自我介绍_3分钟.md`、`导师_张老师_方向教育技术.md`

## 说明

- 网站（`06_保研网站`）通过「启动本地服务」可以直接往 `02_提交材料` 拖拽上传文件。
- 文件夹只在本机，不会被上传到任何地方。

生成时间：%s
''' % datetime.date.today().isoformat())

print('目录已创建/确认：%d 所学校，新建子目录 %d 个' % (len(schools), created))

# ---------- 扫描官方文件，生成 downloads.js ----------
GROUPS = [
    {
        'name': '湖南省选调生 · 2027 年（最新）',
        'desc': '湖南省2027年定向/常规选调公告与全部附件',
        'dirs': [os.path.join(ROOT, '数据', '选调生', '2027')],
        'src': 'https://www.hxw.gov.cn/content/2026/09/19/14936134.html',
    },
    {
        'name': '湖南省选调生 · 2026 年（对比用）',
        'desc': '上一年度公告与附件，用于观察政策变化',
        'dirs': [os.path.join(ROOT, '数据', '选调生', '2026')],
        'src': 'https://www.hxw.gov.cn/content/2025/10/16/14815306.html',
    },
    {
        'name': '湖南师范大学 · 2027 推免',
        'desc': '本校推免章程、招生专业目录、各学院联系方式、思政审查表',
        'dirs': [os.path.join(ROOT, '院校', '湖南师范大学', '01_官方文件')],
        'src': 'https://yjsy.hunnu.edu.cn/info/1027/16309.htm',
    },
]

def rel(p):
    return os.path.relpath(p, ROOT).replace('\\', '/')

out = []
for g in GROUPS:
    files = []
    for d in g['dirs']:
        if not os.path.isdir(d):
            continue
        for name in sorted(os.listdir(d)):
            p = os.path.join(d, name)
            if not os.path.isfile(p):
                continue
            st = os.stat(p)
            files.append({
                'name': name,
                'path': rel(p),
                'size': st.st_size,
                'mtime': datetime.datetime.fromtimestamp(st.st_mtime).strftime('%Y-%m-%d'),
            })
    out.append({'name': g['name'], 'desc': g['desc'], 'src': g['src'], 'files': files})

with open(os.path.join(ROOT, 'data', 'downloads.js'), 'w', encoding='utf-8') as f:
    f.write('// 本地官方文件清单（由 工具/create_workspaces.py 自动生成）\n')
    f.write('window.DOWNLOADS = ' + json.dumps(out, ensure_ascii=False, indent=1) + ';\n')
print('downloads.js 已生成，共 %d 组 / %d 个文件' % (len(out), sum(len(g['files']) for g in out)))

# ---------- 扫描每所学校的 01_官方文件，生成 local-files.js ----------
STAGE_RULES = [
    ('夏令营', ['夏令营', '暑期学校', '优秀大学生']),
    ('拟录取公示', ['拟录取', '公示', '名单', '结果', '统计']),
    ('复试', ['复试', '面试', '考核']),
    ('预报名', ['预报名', '预报']),
    ('推免办法', ['推免', '免试', '推荐免试', '接收推荐']),
]
STAGE_ORDER = {'夏令营': 0, '推免办法': 1, '预报名': 2, '复试': 3, '拟录取公示': 4, '其他': 9}


def classify(text):
    for name, kws in STAGE_RULES:
        if any(k in str(text) for k in kws):
            return name
    return '其他'


local = {}
sch_dir = os.path.join(ROOT, '院校')
for s in schools:
    d = os.path.join(sch_dir, s['name'], '01_官方文件')
    if not os.path.isdir(d):
        continue
    files = []
    for cur, _dirs, names in os.walk(d):
        for name in names:
            p = os.path.join(cur, name)
            st = os.stat(p)
            grp = os.path.relpath(cur, d).replace('\\', '/')
            grp = '' if grp == '.' else grp
            m = re.match(r'(20\d{2})', grp) or re.match(r'(20\d{2})', name)
            year = int(m.group(1)) if m else 0
            files.append({
                'name': name,
                'path': rel(p),
                'size': st.st_size,
                'mtime': datetime.datetime.fromtimestamp(st.st_mtime).strftime('%Y-%m-%d'),
                'group': grp,
                'year': year,
                'stage': classify(grp or name),
            })
    if files:
        files.sort(key=lambda x: (x['name']))
        files.sort(key=lambda x: STAGE_ORDER.get(x['stage'], 9))
        files.sort(key=lambda x: -x['year'])
        local[s['name']] = files

with open(os.path.join(ROOT, 'data', 'local-files.js'), 'w', encoding='utf-8') as f:
    f.write('// 各校 01_官方文件 目录下已存文件（由 工具/create_workspaces.py 自动生成）\n')
    f.write('window.LOCAL_FILES = ' + json.dumps(local, ensure_ascii=False, indent=1) + ';\n')
print('local-files.js 已生成：%d 所学校 / %d 个文件' % (len(local), sum(len(v) for v in local.values())))
