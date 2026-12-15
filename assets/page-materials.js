/* 通用材料清单页 + 机试/面试准备清单 */
(function () {
  'use strict';
  const A = window.APP;

  function checklistItems(items, prefix) {
    return items.map(function (it) {
      const uid = 'global|' + prefix + '|' + it.id;
      const done = A.isChecked(uid);
      return '<li class="' + (done ? 'done' : '') + '" data-uid="' + A.esc(uid) + '">' +
        '<input type="checkbox" ' + (done ? 'checked' : '') + '>' +
        '<div class="item-main"><b>' + A.esc(it.name) + '</b>' +
        (it.core ? ' <span class="badge badge-warn">必备</span>' : '') +
        '<div class="desc">' + A.esc(it.desc || '') + '</div></div></li>';
    }).join('');
  }

  function render() {
    document.getElementById('stageGrid').innerHTML = window.STAGES.map(function (st) {
      return '<div class="card"><h3>' + A.esc(st.name) + ' <span class="badge">' + A.esc(st.when) + '</span></h3>' +
        '<p class="hint">' + A.esc(st.desc) + '</p>' +
        '<ul class="checklist mt-16">' + checklistItems(st.items, st.id) + '</ul>' +
        (st.source ? '<div class="notice small mt-16">依据：<a href="' + A.esc(st.source.url) + '" target="_blank" rel="noopener">' + A.esc(st.source.name) + '</a></div>' : '') +
        '</div>';
    }).join('');

    // 机试 / 面试准备（独立板块）
    const prep = window.INTERVIEW_PREP;
    const grid = document.getElementById('prepGrid');
    if (prep && grid) {
      grid.innerHTML = prep.groups.map(function (g) {
        return '<div class="card"><h3>' + A.esc(g.name) +
          (g.badge ? ' <span class="badge badge-cs">' + A.esc(g.badge) + '</span>' : '') + '</h3>' +
          '<p class="hint">' + A.esc(g.desc) + '</p>' +
          '<ul class="checklist mt-16">' + checklistItems(g.items, 'prep-' + g.id) + '</ul></div>';
      }).join('');
    }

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
    let total = 0, done = 0;
    window.STAGES.forEach(function (s) {
      s.items.forEach(function (it) {
        total++;
        if (A.isChecked('global|' + s.id + '|' + it.id)) done++;
      });
    });
    document.getElementById('total').textContent = '总进度 ' + done + '/' + total;

    const prep = window.INTERVIEW_PREP;
    const el = document.getElementById('prepTotal');
    if (prep && el) {
      let pt = 0, pd = 0;
      prep.groups.forEach(function (g) {
        g.items.forEach(function (it) {
          pt++;
          if (A.isChecked('global|prep-' + g.id + '|' + it.id)) pd++;
        });
      });
      el.textContent = '准备进度 ' + pd + '/' + pt;
    }
  }

  document.addEventListener('DOMContentLoaded', render);
})();
