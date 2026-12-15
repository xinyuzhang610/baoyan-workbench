# -*- coding: utf-8 -*-
"""每日维护：清理垃圾、刷新产出、汇报状态。
可手动运行（其他功能.bat → 13），也会在每日任务（task_runner）末尾自动执行。
"""
import io
import os
import subprocess
import sys
from datetime import datetime

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)          # 06_保研网站
WS = os.path.dirname(ROOT)            # 6_保研
LOG = os.path.join(HERE, 'maintenance_log.txt')
NODE = r'C:\Program Files\nodejs\node.exe'

lines = []


def say(msg):
    lines.append(msg)
    print(msg)


def rm(path):
    import shutil
    try:
        if os.path.isdir(path):
            shutil.rmtree(path)
            return True
        if os.path.isfile(path):
            os.remove(path)
            return True
    except Exception:
        pass
    return False


def clean():
    removed = []
    # 1) __pycache__
    for base in (ROOT, WS):
        for cur, dirs, _files in os.walk(base):
            if '__pycache__' in dirs and '.git' not in cur:
                p = os.path.join(cur, '__pycache__')
                if rm(p):
                    removed.append(os.path.relpath(p, WS))
                dirs.remove('__pycache__')
    # 2) 临时目录
    for rel in (os.path.join('06_保研网站', '_curate'),):
        p = os.path.join(WS, rel)
        if os.path.exists(p) and rm(p):
            removed.append(rel)
    # 3) 日志瘦身（超过 200KB 只留最后 80KB）
    for name in ('push_log.txt', 'auto_log.txt', 'tunnel.log', 'maintenance_log.txt'):
        p = os.path.join(HERE, name)
        try:
            if os.path.exists(p) and os.path.getsize(p) > 200 * 1024:
                data = open(p, 'rb').read()[-80 * 1024:]
                open(p, 'wb').write(data)
                removed.append(name + '（瘦身）')
        except Exception:
            pass
    say('[清理] %s' % ('、'.join(removed) if removed else '无垃圾'))


def run(rel, cwd=ROOT):
    try:
        p = subprocess.run([sys.executable, os.path.join(ROOT, rel)], cwd=cwd,
                           capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=300)
        return p.returncode, (p.stdout or '').strip().splitlines()[-1:] or ['']
    except Exception as e:
        return -1, [str(e)[:80]]


def refresh():
    """数据比产物新时重新生成"""
    data_dir = os.path.join(ROOT, 'data')
    src = [os.path.join(data_dir, f) for f in ('events.js', 'resources.js', 'interview-prep.js', 'school-docs.js')]
    src = [p for p in src if os.path.exists(p)]
    out_mobile = os.path.join(ROOT, '发送到手机', '手机版·保研工作台.html')
    out_ics = os.path.join(ROOT, '发送到手机', '保研日历.ics')
    newest = max([os.path.getmtime(p) for p in src] + [0])
    rebuilt = []
    if os.path.exists(NODE) and (not os.path.exists(out_mobile) or os.path.getmtime(out_mobile) < newest):
        subprocess.run([NODE, os.path.join(HERE, '_dump_data.js')], cwd=ROOT, capture_output=True)
        rc2, out = run('工具/build_mobile.py')
        if rc2 == 0:
            rebuilt.append('手机版')
    if not os.path.exists(out_ics) or os.path.getmtime(out_ics) < newest:
        rc, _ = run('工具/gen_ics.py')
        if rc == 0:
            rebuilt.append('日历 ics')
    say('[刷新] %s' % ('、'.join(rebuilt) if rebuilt else '产物已是最新'))


def status():
    # 通知数据新鲜度
    up = os.path.join(ROOT, 'data', 'updates.js')
    fresh = '未知'
    try:
        import re
        s = open(up, encoding='utf-8').read()
        m = re.search(r'"checkedAt"\s*:\s*"([^"]+)"', s) or re.search(r"checkedAt:\s*'([^']+)'", s)
        if m:
            fresh = m.group(1)
            dt = datetime.strptime(fresh, '%Y-%m-%d %H:%M')
            age = (datetime.now() - dt).total_seconds() / 3600
            fresh = '%s（%.1f 小时前）%s' % (fresh, age, '' if age < 48 else ' ⚠️ 超过 48 小时')
    except Exception:
        pass
    say('[状态] 通知数据检查时间: %s' % fresh)
    # 目录大小
    parts = []
    for d in ('06_保研网站', '07_数模比赛', '08_学习笔记'):
        p = os.path.join(WS, d)
        if not os.path.isdir(p):
            continue
        total = 0
        for cur, _dirs, files in os.walk(p):
            for f in files:
                try:
                    total += os.path.getsize(os.path.join(cur, f))
                except Exception:
                    pass
        parts.append('%s %.1fMB' % (d, total / 1024 / 1024))
    say('[状态] 体积: ' + ' / '.join(parts))
    say('[状态] 临时提醒: 检查 %s 下的 csp_ 前缀临时目录是否残留' % '系统 TEMP')


def main():
    now = datetime.now().strftime('%Y-%m-%d %H:%M')
    lines.append('===== 每日维护 %s =====' % now)
    try:
        clean()
    except Exception as e:
        say('[清理] 异常: %s' % str(e)[:100])
    try:
        refresh()
    except Exception as e:
        say('[刷新] 异常: %s' % str(e)[:100])
    try:
        status()
    except Exception as e:
        say('[状态] 异常: %s' % str(e)[:100])
    lines.append('')
    # 写日志（只保留最近 ~300 行）
    try:
        old = open(LOG, encoding='utf-8').read().splitlines() if os.path.exists(LOG) else []
        old = old[-300:]
        open(LOG, 'w', encoding='utf-8').write('\n'.join(old + lines) + '\n')
    except Exception:
        pass


if __name__ == '__main__':
    main()
