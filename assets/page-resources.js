/* 推荐资源页 */
(function () {
  'use strict';
  const A = window.APP;
  const R = window.RESOURCES || { groups: [] };

  function stars(n) {
    if (n === null || n === undefined) return '';
    if (n >= 1000) return '★ ' + (n / 1000).toFixed(1).replace(/\.0$/, '') + 'k';
    return '★ ' + n;
  }

  function render() {
    const el = document.getElementById('resGroups');
    if (!el) return;
    el.innerHTML = R.groups.map(function (g, gi) {
      const items = g.items.map(function (it) {
        const isGH = /^https:\/\/github\.com\//.test(it.url);
        return '<div class="card" style="padding:16px">' +
          '<div class="flex" style="justify-content:space-between;gap:8px;align-items:baseline">' +
          '<a href="' + A.esc(it.url) + '" target="_blank" rel="noopener" style="font-weight:650;font-size:15px">' +
          A.esc(it.name) + (isGH ? ' ↗' : '') + '</a>' +
          (it.stars ? '<span class="badge" title="GitHub 星数">' + A.esc(stars(it.stars)) + '</span>' : '') +
          '</div>' +
          '<div class="small" style="margin-top:6px;color:var(--ink2)">' + A.esc(it.desc || '') + '</div>' +
          (it.lang ? '<div class="small muted" style="margin-top:6px">' + A.esc(it.lang) + '</div>' : '') +
          '</div>';
      }).join('');
      return '<section class="section">' +
        '<div class="section-head"><h2>' + A.esc(g.name) + '</h2><span class="sub">' + A.esc(g.desc) + '</span></div>' +
        '<div class="grid grid-2">' + items + '</div></section>';
    }).join('');
  }

  document.addEventListener('DOMContentLoaded', render);
})();
