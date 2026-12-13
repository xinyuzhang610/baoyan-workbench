/* 时间线与提醒页 */
(function () {
  'use strict';
  const A = window.APP;
  const EV = window.EVENTS || [];
  const UP = window.UPDATES || {};

  const TYPE_BADGE = {
    '准备': '', '冬令营': 'badge-warn', '春令营': 'badge-warn', '夏令营': 'badge-cs', '预推免': 'badge-a',
    '系统': 'badge-ok', '选调': 'badge-p2', '本校': 'badge-p3'
  };

  // 只关心教育技术学 / 计算机相关方向；想看全部就把 RELEVANT 改成 null
  const RELEVANT = /教育技术|现代教育技术|教育学|教育学部|教育学院|教育科学|教师教育|计算机|软件|人工智能|网络空间|信息安全|信息学院|信息科学|信息工程|电子信息|数据科学|智能科学|自动化|通信|师范/;

  function renderTimeline() {
    const today = new Date();
    const list = EV.slice().sort(function (a, b) { return a.date.localeCompare(b.date); });
    document.getElementById('evMeta').textContent = '共 ' + list.length + ' 个节点 · 日期按 2027 届推算，公告发布后请更新 data/events.js';
    document.getElementById('evTimeline').innerHTML = list.map(function (ev) {
      const d = new Date(ev.date + 'T00:00:00+08:00');
      const days = Math.ceil((d - today) / 86400000);
      let cls = '';
      if (days < 0) cls = 'past';
      else if (days <= 30) cls = 'now';
      const when = days > 0 ? ('还有 ' + days + ' 天') : (days === 0 ? '就是今天' : ('已过 ' + (-days) + ' 天'));
      const link = ev.link || '';
      const isExt = /^https?:/.test(link);
      const title = link
        ? '<a href="' + A.esc(link) + '"' + (isExt ? ' target="_blank" rel="noopener"' : '') + '>' + A.esc(ev.title) + '</a>'
        : A.esc(ev.title);
      return '<li class="' + cls + '">' +
        '<div class="t-date">' + A.esc(ev.date) + ' · ' + when + ' <span class="badge ' + (TYPE_BADGE[ev.type] || '') + '">' + A.esc(ev.type) + '</span></div>' +
        '<div class="t-title">' + title + '</div>' +
        '<div class="t-desc">' + A.esc(ev.desc || '') + '</div></li>';
    }).join('');
  }

  function renderUpdates() {
    const meta = document.getElementById('updMeta');
    const box = document.getElementById('updBox');
    const cnt = document.getElementById('updCount');
    if (!UP || !UP.checkedAt) {
      if (meta) meta.textContent = '还没有检查记录，先双击 检查更新.bat';
      if (box) box.innerHTML = '<div class="card"><p class="muted small">还没有检查记录。双击 <span class="mono">检查更新.bat</span>，跑完刷新本页。</p></div>';
      if (cnt) cnt.textContent = '';
      return;
    }
    if (meta) meta.textContent = '上次检查：' + UP.checkedAt + ' · 扫描 ' + (UP.scanned || 0) + ' 个栏目';
    if (cnt) cnt.textContent = '新发现 ' + (UP.newCount || 0) + ' 条（已按你的方向过滤）';
    const allItems = UP.newItems || [];
    const items = (RELEVANT && allItems) ? allItems.filter(function (n) {
      return RELEVANT.test((n.title || '') + ' ' + (n.foundFrom || '') + ' ' + (n.school || ''));
    }) : allItems;
    if (!items.length) {
      box.innerHTML = '<div class="card"><p class="small">本次没有与你方向相关的新条目（共扫到 ' + allItems.length + ' 条，多数是其他学院/其他方向）。</p>' +
        '<p class="hint mt-8">建议每周跑一次；5—6 月和 8—9 月每天跑。</p></div>';
      return;
    }
    const bySchool = {};
    items.forEach(function (n) { (bySchool[n.school] = bySchool[n.school] || []).push(n); });
    box.innerHTML = '<div class="grid grid-2">' + Object.keys(bySchool).map(function (s) {
      const rows = bySchool[s].map(function (n) {
        return '<div class="stage-item"><div class="row">' +
          '<a class="small" href="' + A.esc(n.url) + '" target="_blank" rel="noopener">' + A.esc(n.title) + ' ↗</a>' +
          '<span class="date">' + (n.published || n.year || '') + '</span></div>' +
          '<div class="chip-group mt-8"><span class="badge">' + A.esc(n.stage || '') + '</span>' +
          '<span class="chip" style="cursor:default">' + A.esc(n.foundFrom || '') + '</span></div></div>';
      }).join('');
      return '<div class="card"><div class="flex" style="justify-content:space-between">' +
        '<h3 style="margin:0"><a href="school.html?name=' + encodeURIComponent(s) + '">' + A.esc(s) + '</a></h3>' +
        '<span class="badge badge-warn">' + bySchool[s].length + ' 条新</span></div>' + rows + '</div>';
    }).join('') + '</div>';
  }

  document.addEventListener('DOMContentLoaded', function () {
    renderTimeline(); renderUpdates();
  });
})();
