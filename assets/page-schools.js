/* 院校库 */
(function () {
  'use strict';
  const A = window.APP;
  const S = window.SCHOOLS.slice();

  function myList() { return A.getStore('mySchools', []); }
  function isMine(n) { return myList().indexOf(n) >= 0; }
  function toggleMine(n) {
    const l = myList(); const i = l.indexOf(n);
    if (i >= 0) l.splice(i, 1); else l.push(n);
    A.setStore('mySchools', l);
  }

  function initFilters() {
    const regions = Array.from(new Set(S.map(function (s) { return s.region; })));
    const provs = Array.from(new Set(S.map(function (s) { return s.province; })));
    const rSel = document.getElementById('region');
    regions.forEach(function (r) { rSel.insertAdjacentHTML('beforeend', '<option value="' + r + '">' + r + '</option>'); });
    const pSel = document.getElementById('province');
    provs.sort(function (a, b) { return a.localeCompare(b, 'zh'); }).forEach(function (p) {
      pSel.insertAdjacentHTML('beforeend', '<option value="' + p + '">' + p + '</option>');
    });
  }

  function matches(s) {
    const q = document.getElementById('q').value.trim().toLowerCase();
    if (q) {
      const hay = (s.name + ' ' + s.city + ' ' + s.province + ' ' + (s.aliases || []).join(' ')).toLowerCase();
      if (hay.indexOf(q) < 0) return false;
    }
    const tier = document.getElementById('tier').value;
    if (tier && s.tier !== tier) return false;
    const xd = document.getElementById('xd').value;
    if (xd === 'A' && !s.inA45) return false;
    const region = document.getElementById('region').value;
    if (region && s.region !== region) return false;
    const prov = document.getElementById('province').value;
    if (prov && s.province !== prov) return false;
    if (document.getElementById('onlyMine').checked && !isMine(s.name)) return false;
    return true;
  }

  function sortList(list) {
    const mode = document.getElementById('sort').value;
    const tierOrder = { '985': 0, '211': 1, '双一流': 2 };
    if (mode === 'default' || mode === 'priority') {
      // 意向梯队优先，其次 985/211，再次地域、校名
      return list.sort(function (a, b) {
        const pa = A.priorityOf(a), pb = A.priorityOf(b);
        return (pa.tier - pb.tier) || (pa.order - pb.order) ||
          (tierOrder[a.tier] - tierOrder[b.tier]) ||
          a.region.localeCompare(b.region, 'zh') || a.name.localeCompare(b.name, 'zh');
      });
    }
    if (mode === 'tier') return list.sort(function (a, b) { return tierOrder[a.tier] - tierOrder[b.tier] || a.name.localeCompare(b.name, 'zh'); });
    if (mode === 'region') return list.sort(function (a, b) { return a.region.localeCompare(b.region, 'zh') || a.province.localeCompare(b.province, 'zh') || a.name.localeCompare(b.name, 'zh'); });
    return list.sort(function (a, b) { return a.name.localeCompare(b.name, 'zh'); });
  }

  function card(s) {
    const mine = isMine(s.name);
    const star = mine ? '★' : '☆';
    return '<div class="card hover school-card">' +
      '<div class="flag" data-star="' + A.esc(s.name) + '" title="加入/移出我的目标院校" style="cursor:pointer">' + star + '</div>' +
      '<div class="top"><div><div class="name"><a href="school.html?name=' + encodeURIComponent(s.name) + '">' + A.esc(s.name) + '</a></div>' +
      '<div class="meta">' + A.esc(s.province) + ' · ' + A.esc(s.city) + ' · ' + A.esc(s.region) + '</div></div></div>' +
      '<div class="badges">' + A.priorityBadge(s) + ' ' + A.flagBadges(s) + (s.eduTech ? ' <span class="badge badge-ok">教育技术学</span>' : '') + '</div>' +
      '<div class="foot">' +
      '<a class="btn btn-sm btn-primary" href="school.html?name=' + encodeURIComponent(s.name) + '">材料窗口</a>' +
      (s.url ? '<a class="btn btn-sm" href="' + A.esc(s.url) + '" target="_blank" rel="noopener">研究生院 ↗</a>'
        : '<span class="btn btn-sm" style="opacity:.55;cursor:default">官网待补</span>') +
      '</div></div>';
  }

  function render() {
    const list = sortList(S.filter(matches));
    document.getElementById('count').textContent = '共 ' + list.length + ' 所' + (myList().length ? ' · 我的目标 ' + myList().length + ' 所' : '');
    const g = document.getElementById('grid');
    g.innerHTML = list.map(card).join('');
    document.getElementById('empty').classList.toggle('hidden', list.length > 0);
    g.querySelectorAll('[data-star]').forEach(function (el) {
      el.addEventListener('click', function (e) {
        e.preventDefault(); e.stopPropagation();
        toggleMine(el.getAttribute('data-star'));
        render();
      });
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    initFilters();
    ['q', 'tier', 'xd', 'region', 'province', 'sort', 'onlyMine'].forEach(function (id) {
      document.getElementById(id).addEventListener('input', render);
      document.getElementById(id).addEventListener('change', render);
    });
    render();
  });
})();
