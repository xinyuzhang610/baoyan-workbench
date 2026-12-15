# -*- coding: utf-8 -*-
"""提醒推送（可选）：把未来 N 天的事件推到手机

支持：
  bark       —— iOS，下载 Bark App，复制 key（URL 形如 https://api.day.app/xxxxx）
  serverchan —— 微信，Server酱 SendKey（https://sct.ftqq.com）
  wecom      —— 企业微信群机器人 webhook
  pushplus   —— 微信，pushplus token（https://www.pushplus.plus）

配置：编辑 工具/push_config.json（首次运行会自动生成模板）
运行：双击 提醒推送.bat（可加入 Windows 任务计划程序，每天 8:00 跑）
"""
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CONF = os.path.join(HERE, 'push_config.json')
EVENTS_JS = os.path.join(ROOT, 'data', 'events.js')

DEFAULT_CONF = {
    "_说明": "channel 可选 bark / serverchan / wecom / pushplus / none；填对应 token 或 webhook",
    "channel": "none",
    "bark_key": "",
    "serverchan_key": "",
    "wecom_webhook": "",
    "pushplus_token": "",
    "days_ahead": 3
}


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
    return json.loads(src[start:end])



UPDATES_JS = os.path.join(ROOT, 'data', 'updates.js')
STATE = os.path.join(HERE, 'push_state.json')
RELEVANT = re.compile(r'教育技术|现代教育技术|教育学|教育学部|教育学院|教育科学|计算机|软件|人工智能|'
                      r'网络空间|信息安全|信息学院|信息科学|信息工程|电子信息|数据科学|智能科学|师范')


def load_updates():
    try:
        src = open(UPDATES_JS, encoding='utf-8').read()
        marker = 'window.UPDATES = '
        i = src.index(marker) + len(marker)
        depth, end = 0, i
        for k in range(i, len(src)):
            if src[k] == '{':
                depth += 1
            elif src[k] == '}':
                depth -= 1
                if depth == 0:
                    end = k + 1
                    break
        return json.loads(src[i:end])
    except Exception:
        return {}


def pick_new_notices(limit=6):
    up = load_updates()
    items = up.get('newItems') or []
    try:
        state = json.load(open(STATE, encoding='utf-8'))
    except Exception:
        state = {'pushed': []}
    pushed = set(state.get('pushed', []))
    out = []
    for n in items:
        url = n.get('url') or ''
        if not url or url in pushed:
            continue
        ttl = (n.get('title') or '').strip()
        if len(ttl) < 10:
            continue
        if re.fullmatch(r'(暑期夏令营|夏令营报名|夏令营|暑期学校招生|推免生|通知公告|招生信息|招生简章|更多|查看详情)[\s\-—_]*', ttl):
            continue
        hay = ttl + ' ' + (n.get('school') or '') + ' ' + (n.get('foundFrom') or '')
        if not RELEVANT.search(hay):
            continue
        out.append(n)
        if len(out) >= limit:
            break
    return out, pushed, state


def save_pushed(items, pushed, state):
    try:
        pushed |= {(n.get('url') or '') for n in items}
        state['pushed'] = sorted(pushed)[-800:]
        tmp = STATE + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(state, f, ensure_ascii=False)
        os.replace(tmp, STATE)
    except Exception as e:
        print('（提示：推送状态未能保存，明天可能重复推送同一批通知：%s）' % str(e)[:60])



PRIVATE = os.path.join(HERE, 'private_reminders.json')


def load_private():
    try:
        return json.load(open(PRIVATE, encoding='utf-8'))
    except Exception:
        return []


def build_private(days):
    from datetime import datetime, timedelta
    today = datetime.now().date()
    horizon = today + timedelta(days=days)
    hits = []
    for r in load_private():
        try:
            d = datetime.strptime(r['date'], '%Y-%m-%d').date()
        except Exception:
            continue
        if today <= d <= horizon:
            hits.append('· %s（%d 天后）%s\n  %s\n  %s' % (r['date'], (d - today).days, r['title'], r.get('note',''), r.get('link','')))
    return hits


def build_text(days):
    today = datetime.now().date()
    horizon = today + timedelta(days=days)
    hits = []
    for ev in load_events():
        d = datetime.strptime(ev['date'], '%Y-%m-%d').date()
        delta = (d - today).days
        if -1 <= delta <= days:
            tag = '就是今天' if delta == 0 else ('明天' if delta == 1 else ('%d 天后' % delta if delta > 1 else '已过'))
            hits.append('· %s（%s 后）%s：%s' % (ev['date'], tag, ev.get('type', ''), ev['title']))
    if not hits:
        return '', ''
    head = '保研提醒 · %s 起 %d 天内事项' % (today.isoformat(), days)
    return head, '\n'.join(hits)


def send(conf, title, body):
    channel = (conf.get('channel') or 'none').lower()
    data = urllib.parse.urlencode({'title': title, 'body': body}).encode()

    def post(url, payload_bytes, headers=None):
        req = urllib.request.Request(url, data=payload_bytes, headers=headers or {'Content-Type': 'application/x-www-form-urlencoded'})
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.read()[:200]

    if channel == 'bark':
        key = conf.get('bark_key', '').strip().strip('/')
        if not key:
            raise SystemExit('bark_key 未配置')
        url = 'https://api.day.app/%s/%s/%s' % (key, urllib.parse.quote(title), urllib.parse.quote(body))
        return post(url, b'')
    if channel == 'serverchan':
        k = conf.get('serverchan_key', '').strip()
        if not k:
            raise SystemExit('serverchan_key 未配置')
        return post('https://sctapi.ftqq.com/%s.send' % k,
                    urllib.parse.urlencode({'title': title, 'desp': body}).encode())
    if channel == 'wecom':
        url = conf.get('wecom_webhook', '').strip()
        if not url:
            raise SystemExit('wecom_webhook 未配置')
        payload = json.dumps({'msgtype': 'text', 'text': {'content': title + '\n' + body}}, ensure_ascii=False).encode('utf-8')
        return post(url, payload, {'Content-Type': 'application/json'})
    if channel == 'pushplus':
        t = conf.get('pushplus_token', '').strip()
        if not t:
            raise SystemExit('pushplus_token 未配置')
        return post('https://www.pushplus.plus/send',
                    json.dumps({'token': t, 'title': title, 'content': body.replace('\n', '<br>')}, ensure_ascii=False).encode(),
                    {'Content-Type': 'application/json'})
    raise SystemExit('channel 未配置（见 工具/push_config.json）')


def main():
    if not os.path.exists(CONF):
        with open(CONF, 'w', encoding='utf-8') as f:
            json.dump(DEFAULT_CONF, f, ensure_ascii=False, indent=1)
        print('已生成配置模板：%s' % CONF)
        print('请填写 channel 与对应 key 后重新运行。')
        return
    with open(CONF, encoding='utf-8-sig') as f:
        conf = json.load(f)
    days = int(conf.get('days_ahead') or 3)
    for i, a in enumerate(sys.argv):
        if a == '--days' and i + 1 < len(sys.argv):
            days = int(sys.argv[i + 1])
    if '--test' in sys.argv:
        title = '保研工作台 · 推送测试'
        body = ('如果你收到这条消息，说明微信推送已经配好了。\n'
                '以后每天会把「3 天内的事项」和「新发现的推免通知」推到这里。\n'
                '（当前时间 %s）' % datetime.now().strftime('%Y-%m-%d %H:%M'))
        resp = send(conf, title, body)
        print('测试推送已发送，响应：', resp)
        return
    title, body = build_text(days)
    priv = build_private(days)
    if priv:
        body = (body + '\n\n【北师大 · 私密提醒】\n' + '\n'.join(priv)) if body else ('【北师大 · 私密提醒】\n' + '\n'.join(priv))
        title = title or '保研：北师大提醒'
    notices, pushed, state = pick_new_notices()
    if notices:
        lines = []
        for n in notices:
            lines.append('· [%s] %s\n  %s' % (n.get('school', ''), (n.get('title') or '')[:60], n.get('url', '')))
        body = (body + '\n\n【新发现通知】\n' + '\n'.join(lines)) if body else ('【新发现通知】\n' + '\n'.join(lines))
        title = title or ('保研：发现 %d 条新通知' % len(notices))
    if not body:
        print('未来 %d 天没有事件，也没有新通知，不推送。' % days)
        return
    print('准备推送：\n' + title + '\n' + body)
    if '--dry-run' in sys.argv:
        print('（--dry-run：未发送）')
        return
    try:
        resp = send(conf, title, body)
        save_pushed(notices, pushed, state)
        print('已推送，响应：', resp)
    except SystemExit as e:
        print('未推送：', e)
    except Exception as e:
        print('推送失败：', str(e)[:120])


if __name__ == '__main__':
    main()
