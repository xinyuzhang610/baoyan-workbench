/* 通用材料清单页 + 机试/面试准备 + 填报信息卡 + 数据备份 */
(function () {
  'use strict';
  const A = window.APP;

  const PROFILE_FIELDS = [
    { k: 'name', label: '姓名', ph: '例：张三' },
    { k: 'sid', label: '学号', ph: '例：202430012013' },
    { k: 'school', label: '本科学校', ph: '例：湖南师范大学' },
    { k: 'major', label: '本科专业', ph: '例：教育技术学' },
    { k: 'grade', label: '年级 / 预计毕业', ph: '例：2024级 / 2028年6月' },
    { k: 'rank', label: '专业排名', ph: '例：8/120（前 6.7%）' },
    { k: 'gpa', label: '绩点 / 加权', ph: '例：3.8/4.0' },
    { k: 'cet4', label: '四级成绩', ph: '例：560' },
    { k: 'cet6', label: '六级成绩', ph: '例：480' },
    { k: 'phone', label: '手机', ph: '例：138****' },
    { k: 'email', label: '邮箱', ph: '例：name@qq.com' },
    { k: 'addr', label: '通讯地址 / 邮编', ph: '例：湖南省长沙市…' },
    { k: 'teacher', label: '推荐人（2 位）', ph: '例：王老师（副教授）…' },
    { k: 'awards', label: '主要获奖', ph: '例：国家奖学金、蓝桥杯省一' },
    { k: 'research', label: '科研 / 项目', ph: '例：大创省级、论文一篇' },
    { k: 'target', label: '报考方向', ph: '例：教育技术学 / 计算机技术' },
  ];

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

  // ---------- 填报信息卡 ----------
  function profileData() {
    return A.getStore('profile', {}) || {};
  }

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).then(function () { return true; }).catch(function () { return fallbackCopy(text); });
    }
    return Promise.resolve(fallbackCopy(text));
  }

  function fallbackCopy(text) {
    try {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      const ok = document.execCommand('copy');
      document.body.removeChild(ta);
      return ok;
    } catch (e) { return false; }
  }

  function allProfileText() {
    const d = profileData();
    return PROFILE_FIELDS.filter(function (f) { return (d[f.k] || '').trim(); })
      .map(function (f) { return f.label + '：' + d[f.k]; }).join('\n');
  }

  function renderProfile() {
    const box = document.getElementById('profileBox');
    if (!box) return;
    const d = profileData();
    box.innerHTML = '<div class="profile-grid">' + PROFILE_FIELDS.map(function (f) {
      return '<div class="profile-row">' +
        '<label for="pf_' + f.k + '">' + A.esc(f.label) + '</label>' +
        '<div class="flex" style="gap:6px">' +
        '<input id="pf_' + f.k + '" data-k="' + f.k + '" value="' + A.esc(d[f.k] || '') + '" placeholder="' + A.esc(f.ph || '') + '">' +
        '<button class="btn btn-sm" data-copy="' + f.k + '" title="复制这一项">复制</button>' +
        '</div></div>';
    }).join('') + '</div>' +
    '<div class="btn-row mt-16">' +
    '<button class="btn btn-primary btn-sm" id="btnCopyAll">复制全部（用于报名系统粘贴）</button>' +
    '<button class="btn btn-sm" id="btnClearProfile">清空信息卡</button>' +
    '<span class="small muted" id="profileTip"></span>' +
    '</div>';
    box.querySelectorAll('input[data-k]').forEach(function (inp) {
      inp.addEventListener('input', function () {
        const cur = profileData();
        cur[inp.getAttribute('data-k')] = inp.value;
        A.setStore('profile', cur);
        document.getElementById('profileTip').textContent = '已自动保存到本机浏览器';
      });
    });
    box.querySelectorAll('button[data-copy]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        const k = btn.getAttribute('data-copy');
        const val = (profileData()[k] || '').trim();
        if (!val) { document.getElementById('profileTip').textContent = '这一项还没填'; return; }
        copyText(val).then(function (ok) {
          document.getElementById('profileTip').textContent = ok ? '已复制：' + val : '复制失败，请手动选中复制';
        });
      });
    });
    const all = document.getElementById('btnCopyAll');
    if (all) all.addEventListener('click', function () {
      const t = allProfileText();
      if (!t) { document.getElementById('profileTip').textContent = '信息卡还是空的，先填几项'; return; }
      copyText(t).then(function (ok) {
        document.getElementById('profileTip').textContent = ok ? '已复制全部（' + t.split('\n').length + ' 项）' : '复制失败';
      });
    });
    const clr = document.getElementById('btnClearProfile');
    if (clr) clr.addEventListener('click', function () {
      if (!confirm('清空信息卡？此操作不可撤销（备份文件不受影响）')) return;
      A.setStore('profile', {});
      renderProfile();
    });
  }

  // ---------- 数据备份 / 恢复 ----------
  const PREFIX = 'bydy.';

  function snapshot() {
    const out = {};
    for (let i = 0; i < localStorage.length; i++) {
      const k = localStorage.key(i);
      if (k && k.indexOf(PREFIX) === 0) out[k] = localStorage.getItem(k);
    }
    return out;
  }

  function downloadBackup() {
    const payload = {
      app: 'baoyan-workbench',
      version: 1,
      exportedAt: new Date().toISOString(),
      data: snapshot(),
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = '保研工作台备份-' + new Date().toISOString().slice(0, 10) + '.json';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(url); }, 2000);
    const tip = document.getElementById('backupTip');
    if (tip) tip.textContent = '已导出备份（' + Object.keys(payload.data).length + ' 项本地数据）';
  }

  function importBackup(file) {
    const reader = new FileReader();
    reader.onload = function () {
      try {
        const obj = JSON.parse(String(reader.result || ''));
        const data = obj && obj.data ? obj.data : obj;
        if (!data || typeof data !== 'object') throw new Error('格式不对');
        const keys = Object.keys(data).filter(function (k) { return k.indexOf(PREFIX) === 0; });
        if (!keys.length) { alert('备份里没有可恢复的数据（需要 bydy. 开头的键）'); return; }
        if (!confirm('将恢复 ' + keys.length + ' 项本地数据（覆盖同名的当前数据），继续？')) return;
        keys.forEach(function (k) { localStorage.setItem(k, data[k]); });
        const tip = document.getElementById('backupTip');
        if (tip) tip.textContent = '已恢复 ' + keys.length + ' 项，3 秒后刷新页面…';
        setTimeout(function () { location.reload(); }, 1200);
      } catch (e) {
        alert('导入失败：' + e.message);
      }
    };
    reader.readAsText(file);
  }

  function bindBackup() {
    const exp = document.getElementById('btnExport');
    if (exp) exp.addEventListener('click', downloadBackup);
    const imp = document.getElementById('impFile');
    if (imp) imp.addEventListener('change', function () {
      if (imp.files && imp.files[0]) importBackup(imp.files[0]);
    });
    const clr = document.getElementById('btnResetAll');
    if (clr) clr.addEventListener('click', function () {
      if (!confirm('清空全部本地数据（勾选进度、备注、收藏、信息卡）？建议先导出备份。')) return;
      Object.keys(snapshot()).forEach(function (k) { localStorage.removeItem(k); });
      const tip = document.getElementById('backupTip');
      if (tip) tip.textContent = '已清空，3 秒后刷新页面…';
      setTimeout(function () { location.reload(); }, 1200);
    });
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

    renderProfile();
    bindBackup();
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
    const el = document.getElementById('total');
    if (el) el.textContent = '总进度 ' + done + '/' + total;

    const prep = window.INTERVIEW_PREP;
    const pt = document.getElementById('prepTotal');
    if (prep && pt) {
      let t = 0, d = 0;
      prep.groups.forEach(function (g) {
        g.items.forEach(function (it) {
          t++;
          if (A.isChecked('global|prep-' + g.id + '|' + it.id)) d++;
        });
      });
      pt.textContent = '准备进度 ' + d + '/' + t;
    }
  }

  document.addEventListener('DOMContentLoaded', render);
})();
