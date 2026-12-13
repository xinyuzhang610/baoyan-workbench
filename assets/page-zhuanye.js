/* 专业方向页 */
(function () {
  'use strict';
  const A = window.APP;
  const E = window.EDUTECH;

  function renderCodes() {
    document.getElementById('codeGrid').innerHTML = E.codes.map(function (c) {
      return '<div class="card"><h3><span class="mono badge">' + A.esc(c.code) + '</span> ' + A.esc(c.name) + '</h3>' +
        '<p class="small muted">' + A.esc(c.category) + '</p><p class="mt-8">' + A.esc(c.note) + '</p></div>';
    }).join('');
  }

  function renderMapping() {
    const rows = [['学历类型', '专业名称', '是否在目录', '归入大类', '学科', '说明']].concat(
      E.mapping.map(function (m) { return [m.level, m.name, m.inCatalog ? '✔ 在目录内' : '✘ 未单列', m.cat, m.sub, m.note]; })
    );
    document.getElementById('mapTable').innerHTML = rows.map(function (r, i) {
      const tag = i === 0 ? 'th' : 'td';
      return '<tr>' + r.map(function (c) {
        let style = '';
        if (i > 0 && c === '✔ 在目录内') style = ' style="color:#2e7d5b;font-weight:600"';
        if (i > 0 && c && c.indexOf('✘') === 0) style = ' style="color:#b3402f;font-weight:600"';
        return '<' + tag + style + '>' + A.esc(c) + '</' + tag + '>';
      }).join('') + '</tr>';
    }).join('');
  }

  function statusOf(x) {
    if (x.indexOf('有') === 0) return '有';
    if (x.indexOf('无') === 0) return '无';
    return '未确认';
  }

  function renderA45() {
    const st = document.getElementById('fStatus').value;
    const q = document.getElementById('fQ').value.trim();
    let list = E.schoolsA45.slice();
    if (st) list = list.filter(function (s) { return statusOf(s.xueshu) === st; });
    if (q) list = list.filter(function (s) { return s.name.indexOf(q) >= 0; });
    document.getElementById('a45Count').textContent = '共 ' + list.length + ' 所';
    const head = '<thead><tr><th>学校</th><th>教育技术学（学硕）</th><th>现代教育技术（专硕）</th><th>学院</th><th>计算机评估</th></tr></thead>';
    const body = list.map(function (s) {
      const cls = statusOf(s.xueshu) === '有' ? 'badge-ok' : statusOf(s.xueshu) === '无' ? 'badge-warn' : '';
      return '<tr><td><a href="school.html?name=' + encodeURIComponent(s.name) + '">' + A.esc(s.name) + '</a>' +
        (s.best ? ' <span class="badge badge-a">重点</span>' : '') + '</td>' +
        '<td class="small"><span class="badge ' + cls + '">' + A.esc(statusOf(s.xueshu)) + '</span> ' +
        A.esc(s.xueshu.replace(/^(有|无|未确认)（?/, '').replace(/）$/, '') || '—') + '</td>' +
        '<td class="small">' + A.esc(s.zhuanshuo) + '</td><td class="small muted">' + A.esc(s.college) + '</td>' +
        '<td class="small"><b>' + A.esc(s.cs) + '</b></td></tr>';
    }).join('');
    document.getElementById('a45Table').innerHTML = head + '<tbody>' + body + '</tbody>';
  }

  function renderStrong() {
    document.getElementById('strongGrid').innerHTML = E.schoolsStrong12.map(function (s) {
      return '<div class="card school-card"><div class="top"><div><div class="name">' + A.esc(s.name) + '</div>' +
        '<div class="meta">教育学评估 <b>' + A.esc(s.edu) + '</b></div></div></div>' +
        '<div class="badges"><span class="badge badge-b">选调 B 类</span><span class="badge">学硕 ' + A.esc(s.xueshu) + '</span><span class="badge">专硕 ' + A.esc(s.zhuanshuo) + '</span></div>' +
        '<div class="foot"><a class="btn btn-sm" href="school.html?name=' + encodeURIComponent(s.name) + '">院校详情</a></div></div>';
    }).join('');
  }

  function renderCs() {
    const order = ['A+', 'A', 'A-', 'B+', 'B', 'B-', 'C', 'C-'];
    document.getElementById('csGrid').innerHTML = order.map(function (k) {
      const list = E.csRanks[k] || [];
      return '<div class="card"><h3>评估 ' + k + '</h3><div class="chip-group mt-8">' +
        list.map(function (n) {
          const inA = (window.SCHOOL_LINKS || {})[n];
          return '<a class="chip" style="text-decoration:none" href="school.html?name=' + encodeURIComponent(n) + '">' + A.esc(n) + '</a>';
        }).join('') + '</div></div>';
    }).join('');
  }

  function renderConclusion() {
    const items = [
      { t: '如果主方向是教育技术学', d: '40 所 45 校里只有约 7 所可作目标（清华、北大、北师大、华东师大、东南、湖南大学、湖南师大）。更稳的池子是 12 所强校，但它们都不在 A 类名单，只能报 B 类。' },
      { t: '如果主方向是计算机', d: '45 所 A 类里有大量 A+/A/A- 学科，选调 A 类（省直）机会最大；且「电子信息和计算机类」是 2027 年岗位表里出现频率最高的专业要求之一（12 个岗位）。' },
      { t: '最稳的组合', d: '读计算机类硕士（专业名必须是「计算机科学与技术 / 软件工程 / 网络空间安全 / 电子信息」之一）+ 45 所 A 类院校 → 同时满足 A 类院校门槛与「电子信息和计算机类」专业要求。' },
      { t: '要避开的坑', d: '① 读「现代教育技术 045114」，专业名可能不在目录里；② 读 078401 但学校发的是理学学位、专业名写成别的；③ 读教育技术学却指望报「电子信息和计算机类」岗位——目录里它属于教育学类，报不了。' },
      { t: '仍待确认的', d: '45 所里 28 所教育技术学招生情况未确认、兰州大学与中国政法大学官网需人工复核。报名前请以各校当年招生专业目录与省委组织部答复为准。' },
    ];
    document.getElementById('conclusion').innerHTML = items.map(function (i) {
      return '<li><div class="item-main"><b>' + A.esc(i.t) + '</b><div class="desc">' + A.esc(i.d) + '</div></div></li>';
    }).join('');
  }

  document.addEventListener('DOMContentLoaded', function () {
    renderCodes(); renderMapping(); renderA45(); renderStrong(); renderCs(); renderConclusion();
    ['fStatus', 'fQ'].forEach(function (id) {
      document.getElementById(id).addEventListener('input', renderA45);
      document.getElementById(id).addEventListener('change', renderA45);
    });
  });
})();
