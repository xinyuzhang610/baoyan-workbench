/* 通用材料清单页 */
(function () {
  'use strict';
  const A = window.APP;

  function render() {
    document.getElementById('stageGrid').innerHTML = window.STAGES.map(function (st) {
      const items = st.items.map(function (it) {
        const uid = 'global|' + st.id + '|' + it.id;
        const done = A.isChecked(uid);
        return '<li class="' + (done ? 'done' : '') + '" data-uid="' + A.esc(uid) + '">' +
          '<input type="checkbox" ' + (done ? 'checked' : '') + '>' +
          '<div class="item-main"><b>' + A.esc(it.name) + '</b>' + (it.core ? ' <span class="badge badge-warn">必备</span>' : '') +
          '<div class="desc">' + A.esc(it.desc || '') + '</div></div></li>';
      }).join('');
      return '<div class="card"><h3>' + A.esc(st.name) + ' <span class="badge">' + A.esc(st.when) + '</span></h3>' +
        '<p class="hint">' + A.esc(st.desc) + '</p>' +
        '<ul class="checklist mt-16">' + items + '</ul>' +
        (st.source ? '<div class="notice small mt-16">依据：<a href="' + A.esc(st.source.url) + '" target="_blank" rel="noopener">' + A.esc(st.source.name) + '</a></div>' : '') +
        '</div>';
    }).join('');

    document.querySelectorAll('.checklist li').forEach(function (li) {
      li.querySelector('input').addEventListener('change', function () {
        const on = A.toggleCheck(li.getAttribute('data-uid'));
        li.classList.toggle('done', on);
        progress();
      });
    });
    progress();
  }

  function progress() {
    const total = window.STAGES.reduce(function (n, s) { return n + s.items.length; }, 0);
    let done = 0;
    window.STAGES.forEach(function (s) {
      s.items.forEach(function (it) { if (A.isChecked('global|' + s.id + '|' + it.id)) done++; });
    });
    document.getElementById('total').textContent = '总进度 ' + done + '/' + total;
  }

  document.addEventListener('DOMContentLoaded', render);
})();
