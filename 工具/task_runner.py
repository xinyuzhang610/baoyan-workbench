# -*- coding: utf-8 -*-
"""定时任务执行器：check_updates + remind_push，写带时间戳的日志（由 pythonw 无窗口运行）"""
import os
import subprocess
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOG = os.path.join(HERE, 'auto_log.txt')
PY = sys.executable


def log(msg):
    line = '[%s] %s\n' % (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), msg)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(line)


def run(rel, timeout=600):
    start = datetime.now()
    try:
        p = subprocess.run([PY, os.path.join(ROOT, rel)], cwd=ROOT,
                           capture_output=True, text=True, encoding='utf-8', errors='replace',
                           timeout=timeout)
        out = (p.stdout or '').strip().splitlines()
        tail = ' | '.join(out[-3:]) if out else ''
        log('%s 退出码=%s 用时=%.0fs %s' % (rel, p.returncode, (datetime.now()-start).total_seconds(), tail))
        if p.returncode != 0 and p.stderr:
            log('%s stderr: %s' % (rel, (p.stderr or '').strip().splitlines()[-1] if p.stderr.strip() else ''))
        return p.returncode
    except subprocess.TimeoutExpired:
        log('%s 超时（>%ds）' % (rel, timeout))
        return -1
    except Exception as e:
        log('%s 异常: %s' % (rel, str(e)[:120]))
        return -1


def main():
    log('=== 定时任务开始 ===')
    rc1 = run(os.path.join('工具', 'check_updates.py'))
    rc2 = run(os.path.join('工具', 'remind_push.py'))
    run(os.path.join('工具', 'daily_maintenance.py'))
    log('=== 结束（更新 %s / 推送 %s）===' % (rc1, rc2))


if __name__ == '__main__':
    main()