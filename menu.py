# -*- coding: utf-8 -*-
"""保研工作台 · 功能菜单（由 其他功能.bat 调用）"""
import os
import subprocess
import sys

try:
    import ctypes
    ctypes.windll.kernel32.SetConsoleOutputCP(65001)
    ctypes.windll.kernel32.SetConsoleCP(65001)
except Exception:
    pass
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

ROOT = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
TOOL = os.path.join(ROOT, '工具')

MENU = '''
================================================
               保研工作台 · 功能菜单
================================================
  1. 打开网站（启动本地服务）
  2. 检查各校官网更新
  3. 生成手机版页面（发给手机看）
  4. 微信文件归位（手机发来的材料）
  5. 重新导出手机日历
  6. 立即推送一次微信提醒
  7. 设置每天 8:00 自动推送
  8. 设置每 4 小时自动推送（招生旺季）
  9. 取消自动推送
 10. 手机也能访问（局域网模式，可选）
 11. 生成 GitHub 发布包
 12. 手机上像 App 一样用（生成公网网址）
 13. 每日维护（清理垃圾 + 刷新产出 + 状态）
  0. 退出
================================================
'''


def run_py(rel, *args):
    return subprocess.call([PY, os.path.join(ROOT, rel)] + list(args))


def run_cmd(cmd):
    return subprocess.call(cmd, shell=True)


def task_create(schedule_args):
    tr = os.path.join(TOOL, 'push_once.bat')
    cmd = 'schtasks /Create /TN "baoyan-daily-push" /TR "{}" {} /F'.format(tr, schedule_args)
    print('\n执行：', cmd)
    return run_cmd(cmd)


def main():
    while True:
        print(MENU)
        try:
            choice = input('请输入数字后回车：').strip()
        except (EOFError, KeyboardInterrupt):
            return
        if choice == '0':
            return
        print('')
        if choice == '1':
            run_py('server.py')
        elif choice == '2':
            run_py(os.path.join('工具', 'check_updates.py'))
        elif choice == '3':
            node = 'node'
            subprocess.call([node, os.path.join(TOOL, '_dump_data.js')])
            run_py(os.path.join('工具', 'build_mobile.py'))
        elif choice == '4':
            run_py(os.path.join('工具', 'wechat_ingest.py'))
        elif choice == '5':
            run_py(os.path.join('工具', 'gen_ics.py'))
        elif choice == '6':
            run_py(os.path.join('工具', 'remind_push.py'))
        elif choice == '7':
            task_create('/SC DAILY /ST 08:00')
        elif choice == '8':
            task_create('/SC HOURLY /MO 4')
        elif choice == '9':
            run_cmd('schtasks /Delete /TN "baoyan-daily-push" /F')
        elif choice == '10':
            run_py('server.py', '--lan')
        elif choice == '11':
            run_py(os.path.join('工具', 'build_public.py'))
        elif choice == '12':
            run_py(os.path.join('工具', 'tunnel.py'))
        elif choice == '13':
            run_py(os.path.join('工具', 'daily_maintenance.py'))
        else:
            print('请输入 0-11 的数字')
            continue
        try:
            input('\n按回车返回菜单…')
        except (EOFError, KeyboardInterrupt):
            return


if __name__ == '__main__':
    main()
