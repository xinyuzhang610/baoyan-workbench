/* 系统入口页 */
(function () {
  'use strict';
  const A = window.APP;

  function renderGroups() {
    document.getElementById('sysGroups').innerHTML = window.CONFIG.systems.map(function (g) {
      const cards = g.items.map(function (i) {
        return '<a class="card hover" href="' + A.esc(i.url) + '" target="_blank" rel="noopener" style="color:inherit">' +
          '<h3>' + A.esc(i.name) + ' ↗</h3><p class="small">' + A.esc(i.desc) + '</p>' +
          '<p class="hint mono mt-8">' + A.esc(i.url.replace(/^https?:\/\//, '').slice(0, 46)) + '</p></a>';
      }).join('');
      return '<section class="section"><div class="section-head"><h2>' + A.esc(g.group) + '</h2></div>' +
        '<div class="grid grid-3">' + cards + '</div></section>';
    }).join('');
  }

  function renderTable() {
    const q = document.getElementById('q').value.trim();
    const onlyA = document.getElementById('onlyA').checked;
    let list = window.SCHOOLS.filter(function (s) {
      if (onlyA && !s.inA45) return false;
      if (q && s.name.indexOf(q) < 0) return false;
      return true;
    });
    document.getElementById('count').textContent = '共 ' + list.length + ' 所';
    const head = '<thead><tr><th>学校</th><th>研究生招生网</th><th>通知/推免栏目</th><th>入口核验</th></tr></thead>';
    const body = list.map(function (s) {
      const l = window.SCHOOL_LINKS[s.name] || {};
      const st = (window.LINK_STATUS || {})[s.name] || {};
      const nv = (st.notice || {}).verdict;
      const stBadge = nv === '正常' ? '<span class="badge badge-ok">正常</span>'
        : nv === '偏旧' ? '<span class="badge badge-warn">内容偏旧</span>'
          : nv === '可疑' ? '<span class="badge badge-warn">待人工确认</span>'
            : nv === '失败' ? '<span class="badge badge-warn">打不开</span>'
              : '<span class="badge">未核验</span>';
      const link = function (u, txt) {
        return u ? '<a class="small mono" href="' + A.esc(u) + '" target="_blank" rel="noopener">' + A.esc(txt) + ' ↗</a>' : '<span class="muted small">—</span>';
      };
      return '<tr><td><a href="school.html?name=' + encodeURIComponent(s.name) + '">' + A.esc(s.name) + '</a></td>' +
        '<td>' + link(l.url || s.url, '研究生招生网') + '</td>' +
        '<td>' + link(l.notice, '通知公告') + (l.xly ? ' · ' + link(l.xly, '夏令营') : '') + '</td>' +
        '<td>' + stBadge + (st.notice && st.notice.detail ? '<div class="small muted">' + A.esc(st.notice.detail.slice(0, 26)) + '</div>' : '') + '</td></tr>';
    }).join('');
    document.getElementById('tbl').innerHTML = head + '<tbody>' + body + '</tbody>';
  }

  document.addEventListener('DOMContentLoaded', function () {
    renderGroups(); renderTable();
    document.getElementById('q').addEventListener('input', renderTable);
    document.getElementById('onlyA').addEventListener('change', renderTable);
  });
})();
