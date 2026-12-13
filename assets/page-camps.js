/* 院系通知汇总页（年份 → 阶段 → 学院） */
(function () {
  'use strict';
  const A = window.APP;
  const CAMPS = window.DEPT_CAMPS || {};        // 人工核验的夏令营
  const NOTICES = window.DEPT_NOTICES || [];    // 自动抽取的院系通知
  const LINKS = window.DEPT_LINKS || {};
  const STAGES = ['冬令营', '春令营', '夏令营', '推免办法', '预报名', '复试', '拟录取公示', '其他'];

  function all() {
    const out = [];
    Object.keys(CAMPS).forEach(function (school) {
      (CAMPS[school] || []).forEach(function (c) {
        out.push(Object.assign({ school: school, stage: c.stage || '夏令营', verified: true }, c));
      });
    });
    NOTICES.forEach(function (n) {
      out.push(Object.assign({ verified: false }, n));
    });
    return out;
  }

  function mineList() { return A.getStore('mySchools', []); }

  function initYearFilter() {
    const years = Array.from(new Set(all().map(function (c) { return c.year; }).filter(Boolean))).sort(function (a, b) { return b - a; });
    const sel = document.getElementById('year');
    years.forEach(function (y) { sel.insertAdjacentHTML('beforeend', '<option value="' + y + '">' + y + ' 年</option>'); });
  }

  function fieldBadge(f) {
    if (f === '教育技术学') return '<span class="badge badge-edu">教育技术学</span>';
    if (f === '计算机') return '<span class="badge badge-cs">计算机</span>';
    return '';
  }
  function stageBadge(s) {
    const map = {
      '冬令营': 'badge-warn', '春令营': 'badge-warn', '夏令营': 'badge-cs', '推免办法': 'badge-a', '预报名': 'badge-ok',
      '复试': 'badge-warn', '拟录取公示': 'badge-syl', '其他': ''
    };
    return '<span class="badge ' + (map[s] || '') + '">' + A.esc(s) + '</span>';
  }

  function filtered() {
    const q = document.getElementById('q').value.trim().toLowerCase();
    const stage = document.getElementById('stage').value;
    const field = document.getElementById('field').value;
    const year = document.getElementById('year').value;
    const onlyMine = document.getElementById('onlyMine').checked;
    const mine = mineList();
    return all().filter(function (c) {
      if (stage && c.stage !== stage) return false;
      if (field && (c.field || '其他') !== field) return false;
      if (year && String(c.year) !== year) return false;
      if (onlyMine && mine.indexOf(c.school) < 0) return false;
      if (q) {
        const hay = (c.school + ' ' + c.college + ' ' + c.title + ' ' + (c.field || '') + ' ' + (c.stage || '')).toLowerCase();
        if (hay.indexOf(q) < 0) return false;
      }
      return true;
    });
  }

  function sortList(list) {
    const mode = document.getElementById('sort').value;
    const pc = function (n) {
      const s = (window.SCHOOLS || []).find(function (x) { return x.name === n; });
      return A.priorityOf(s || { name: n, inA45: false });
    };
    if (mode === 'school') {
      return list.sort(function (a, b) {
        const pa = pc(a.school), pb = pc(b.school);
        return (pa.tier - pb.tier) || a.school.localeCompare(b.school, 'zh') || (b.year - a.year);
      });
    }
    if (mode === 'college') {
      return list.sort(function (a, b) { return a.college.localeCompare(b.college, 'zh') || (b.year - a.year); });
    }
    return list.sort(function (a, b) {
      return (b.year - a.year) || (STAGES.indexOf(a.stage) - STAGES.indexOf(b.stage)) ||
        (pc(a.school).tier - pc(b.school).tier) || a.school.localeCompare(b.school, 'zh');
    });
  }

  function row(c) {
    return '<div class="stage-item"><div class="row">' +
      '<span><a href="' + A.esc(c.url) + '" target="_blank" rel="noopener">' + A.esc(c.title) + ' ↗</a></span>' +
      '<span class="date">' + A.esc(c.published || '') + '</span></div>' +
      '<div class="chip-group mt-8">' + stageBadge(c.stage) + fieldBadge(c.field) +
      '<span class="chip" style="cursor:default">' + A.esc(c.college) + '</span>' +
      (c.verified ? '<span class="badge badge-ok">已核验</span>' : '<span class="badge">自动抽取</span>') +
      '</div>' +
      (c.note ? '<div class="small muted mt-8">' + A.esc(c.note) + '</div>' : '') +
      '</div>';
  }

  function render() {
    const list = sortList(filtered());
    document.getElementById('count').textContent = '共 ' + list.length + ' 条';
    document.getElementById('empty').classList.toggle('hidden', list.length > 0);
    const mode = document.getElementById('sort').value;
    let html = '';

    if (mode === 'school' || mode === 'college') {
      const g = {};
      list.forEach(function (c) {
        const k = mode === 'school' ? c.school : (c.school + ' · ' + c.college);
        (g[k] = g[k] || []).push(c);
      });
      html = Object.keys(g).map(function (k) {
        return '<div class="card mt-16"><div class="flex" style="justify-content:space-between">' +
          '<h3 style="margin:0">' + A.esc(k) + '</h3><span class="small muted">' + g[k].length + ' 条</span></div>' +
          g[k].map(row).join('') + '</div>';
      }).join('');
    } else {
      const byYear = {};
      list.forEach(function (c) { (byYear[c.year] = byYear[c.year] || []).push(c); });
      Object.keys(byYear).sort(function (a, b) { return b - a; }).forEach(function (y, i) {
        const items = byYear[y];
        const byStage = {};
        items.forEach(function (c) { (byStage[c.stage] = byStage[c.stage] || []).push(c); });
        const body = STAGES.filter(function (s) { return byStage[s]; }).map(function (s) {
          const bySchool = {};
          byStage[s].forEach(function (c) { (bySchool[c.school] = bySchool[c.school] || []).push(c); });
          const inner = Object.keys(bySchool).map(function (school) {
            return '<div style="margin-top:8px"><div class="small" style="font-weight:700">' +
              '<a href="school.html?name=' + encodeURIComponent(school) + '">' + A.esc(school) + '</a></div>' +
              bySchool[school].map(row).join('') + '</div>';
          }).join('');
          return '<div class="stage-group"><div class="stage-head">' + A.esc(s) + ' <span class="n">' + byStage[s].length + ' 条</span></div>' + inner + '</div>';
        }).join('');
        html += '<details class="year-block' + (i === 0 ? ' latest' : '') + '"' + (i === 0 ? ' open' : '') + '>' +
          '<summary>' + y + ' 年 <span class="small muted" style="font-weight:400">' + items.length + ' 条院系通知</span></summary>' +
          '<div class="year-body">' + body + '</div></details>';
      });
    }
    document.getElementById('camps').innerHTML = html;
  }

  function renderDeptLinks() {
    const rows = [];
    Object.keys(LINKS).forEach(function (school) {
      (LINKS[school] || []).forEach(function (l) { rows.push(Object.assign({ school: school }, l)); });
    });
    document.getElementById('deptLinks').innerHTML = rows.map(function (l) {
      return '<div class="card"><div class="flex" style="justify-content:space-between">' +
        '<h3 style="margin:0;font-size:15px">' + A.esc(l.school) + ' · ' + A.esc(l.college) + '</h3>' + fieldBadge(l.field) + '</div>' +
        '<p class="small mt-8"><a href="' + A.esc(l.url) + '" target="_blank" rel="noopener">' + A.esc(l.url.replace(/^https?:\/\//, '')) + ' ↗</a></p>' +
        '<p class="hint">' + A.esc(l.note || '') + '</p></div>';
    }).join('') || '<div class="card"><p class="muted small">暂无学院栏目数据</p></div>';
  }

  document.addEventListener('DOMContentLoaded', function () {
    initYearFilter(); renderDeptLinks(); render();
    ['q', 'sort'].forEach(function (id) {
      document.getElementById(id).addEventListener('input', render);
      document.getElementById(id).addEventListener('change', render);
    });
    ['stage', 'field', 'year'].forEach(function (id) { document.getElementById(id).addEventListener('change', render); });
    document.getElementById('onlyMine').addEventListener('change', render);
  });
})();
