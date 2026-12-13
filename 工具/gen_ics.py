# -*- coding: utf-8 -*-
"""从 data/events.js 生成 保研日历.ics（可导入手机日历，自带提前 7 天 / 1 天提醒）"""
import io
import os
import re
import sys
from datetime import datetime, timedelta, timezone

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ROOT = r'D:\claude\6_保研\06_保研网站'
EVENTS_JS = os.path.join(ROOT, 'data', 'events.js')
OUT_ICS = os.path.join(ROOT, '发送到手机', '保研日历.ics')
BASE_URL = 'http://127.0.0.1:8787/'


def load_events():
    src = open(EVENTS_JS, encoding='utf-8').read()
    start = src.index('window.EVENTS = ') + len('window.EVENTS = ')
    depth, end = 0, start
    for i in range(start, len(src)):
        if src[i] == '[':
            depth += 1
        elif src[i] == ']':
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    import json
    return json.loads(src[start:end])


def esc(s):
    return (str(s or '')
            .replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,')
            .replace('\n', '\\n'))


def fold(line):
    """RFC5545 规定每行不超过 75 字节，超长折行"""
    data = line.encode('utf-8')
    if len(data) <= 73:
        return line
    out, cur = [], b''
    for ch in line:
        b = ch.encode('utf-8')
        if len(cur) + len(b) > 73:
            out.append(cur.decode('utf-8'))
            cur = b
        else:
            cur += b
    if cur:
        out.append(cur.decode('utf-8'))
    return '\r\n '.join(out)


def main():
    os.makedirs(os.path.dirname(OUT_ICS), exist_ok=True)
    events = load_events()
    now = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    lines = [
        'BEGIN:VCALENDAR',
        'VERSION:2.0',
        'PRODID:-//BaoYan Workbench//CN',
        'CALSCALE:GREGORIAN',
        'METHOD:PUBLISH',
        'X-WR-CALNAME:保研日历',
        'X-WR-TIMEZONE:Asia/Shanghai',
    ]
    for ev in events:
        d = datetime.strptime(ev['date'], '%Y-%m-%d')
        day = d.strftime('%Y%m%d')
        link = ev.get('link', '')
        if link and not link.startswith('http'):
            link = BASE_URL + link
        desc = ev.get('desc', '') + ('\n详情：' + link if link else '')
        lines += [
            'BEGIN:VEVENT',
            'UID:%s@baoyan.local' % ev['id'],
            'DTSTAMP:' + now,
            'DTSTART;VALUE=DATE:' + day,
            'DTEND;VALUE=DATE:' + (d + timedelta(days=1)).strftime('%Y%m%d'),
            fold('SUMMARY:' + esc('【' + ev.get('type', '') + '】' + ev['title'])),
            fold('DESCRIPTION:' + esc(desc)),
            'CATEGORIES:' + esc(ev.get('type', '')),
            'TRANSP:TRANSPARENT',
            # 提前 7 天提醒
            'BEGIN:VALARM', 'TRIGGER:-P7D', 'ACTION:DISPLAY',
            fold('DESCRIPTION:' + esc('7 天后：' + ev['title'])), 'END:VALARM',
            # 提前 1 天提醒
            'BEGIN:VALARM', 'TRIGGER:-P1D', 'ACTION:DISPLAY',
            fold('DESCRIPTION:' + esc('明天：' + ev['title'])), 'END:VALARM',
            'END:VEVENT',
        ]
    lines.append('END:VCALENDAR')

    with open(OUT_ICS, 'w', encoding='utf-8', newline='') as f:
        f.write('\r\n'.join(lines) + '\r\n')
    print('已生成：%s（%d 个事件）' % (OUT_ICS, len(events)))


if __name__ == '__main__':
    main()
