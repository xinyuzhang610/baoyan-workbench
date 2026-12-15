/* ===== 公共逻辑：导航、工具、本地服务桥接 ===== */
(function () {
  'use strict';

  // ---------- 导航 ----------
  const NAV = [
    { href: 'index.html', text: '总览' },
    { href: 'schools.html', text: '院校库' },
    { href: 'zhuanye.html', text: '专业方向' },
    { href: 'camps.html', text: '院系通知' },
    { href: 'xuandiao.html', text: '湖南选调' },
    { href: 'materials.html', text: '材料清单' },
    { href: 'timeline.html', text: '时间线与提醒' },
    { href: 'systems.html', text: '系统入口' },
    { href: 'downloads.html', text: '官方文件' },
    { href: 'resources.html', text: '推荐资源' },
  ];

  function renderNav() {
    const cur = (location.pathname.split('/').pop() || 'index.html').toLowerCase();
    const el = document.getElementById('topbar');
    if (!el) return;
    const links = NAV.map(function (n) {
      const active = n.href.toLowerCase() === cur ? ' class="active"' : '';
      return '<a href="' + n.href + '"' + active + '>' + n.text + '</a>';
    }).join('');
    el.innerHTML =
      '<div class="topbar-inner">' +
      '<a class="brand" href="index.html"><span class="brand-mark">研</span><span>保研工作台</span></a>' +
      '<nav class="nav">' + links + '</nav>' +
      '<span class="topbar-tag" id="modeTag">本地文件模式</span>' +
      '</div>';
  }

  // ---------- 存储 ----------
  const STORE_PREFIX = 'bydy.';
  function getStore(key, dft) {
    try {
      const raw = localStorage.getItem(STORE_PREFIX + key);
      return raw === null ? dft : JSON.parse(raw);
    } catch (e) { return dft; }
  }
  function setStore(key, val) {
    try { localStorage.setItem(STORE_PREFIX + key, JSON.stringify(val)); } catch (e) { }
  }
  function toggleCheck(uid) {
    const set = new Set(getStore('checks', []));
    if (set.has(uid)) set.delete(uid); else set.add(uid);
    setStore('checks', Array.from(set));
    return set.has(uid);
  }
  function isChecked(uid) {
    return new Set(getStore('checks', [])).has(uid);
  }

  // ---------- 本地服务（可选） ----------
  // 由 启动本地服务.py 提供：/api/ping /api/open /api/upload /api/list
  const Bridge = {
    available: false,
    base: '',
    async detect() {
      try {
        const r = await fetch('/api/ping', { cache: 'no-store' });
        if (r.ok) {
          const j = await r.json();
          if (j && j.ok) { this.available = true; this.base = ''; return true; }
        }
      } catch (e) { /* file:// 下必然失败 */ }
      this.available = false;
      return false;
    },
    async openFolder(path) {
      const r = await fetch('/api/open?path=' + encodeURIComponent(path), { method: 'POST' });
      return r.ok;
    },
    async upload(path, file) {
      const r = await fetch('/api/upload?path=' + encodeURIComponent(path) + '&name=' + encodeURIComponent(file.name), {
        method: 'POST',
        body: file,
      });
      return r.ok;
    },
    async list(dir) {
      try {
        const r = await fetch('/api/list?path=' + encodeURIComponent(dir));
        if (!r.ok) return [];
        return await r.json();
      } catch (e) { return []; }
    },
  };

  // ---------- 工具 ----------
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function qs(name) {
    return new URLSearchParams(location.search).get(name);
  }
  function fmtDate(d) {
    if (!d) return '';
    return String(d).replace(/-/g, '.');
  }
  function schoolKey(name) {
    return 'school.' + name;
  }
  function daysUntil(dateStr) {
    const target = new Date(dateStr + 'T00:00:00+08:00');
    const now = new Date();
    return Math.ceil((target - now) / 86400000);
  }
  function tierBadge(school) {
    const cls = school.tier === '985' ? 'badge-985' : school.tier === '211' ? 'badge-211' : 'badge-syl';
    return '<span class="badge ' + cls + '">' + esc(school.tier) + '</span>';
  }
  function flagBadges(school) {
    let h = tierBadge(school);
    if (school.inA45) h += ' <span class="badge badge-a" title="湖南定向选调A类（45所，硕士起）">选调A类</span>';
    else if (school.inB147) h += ' <span class="badge badge-b" title="湖南定向选调B类（147所，本科起）">选调B类</span>';
    if (school.province === '湖南') h += ' <span class="badge badge-hn">湖南</span>';
    return h;
  }

  // ---------- 意向梯队 ----------
  function priorityOf(school) {
    const cfg = (window.CONFIG && window.CONFIG.schoolPriority) || [];
    for (let i = 0; i < cfg.length; i++) {
      const t = cfg[i];
      const idx = (t.schools || []).indexOf(school.name);
      if (idx >= 0) return { tier: t.tier, label: t.label, order: idx };
    }
    if (school.inA45) return { tier: 4, label: '其他 A 类', order: 999 };
    if (school.inB147) return { tier: 5, label: '其他 B 类', order: 999 };
    return { tier: 9, label: '其他', order: 999 };
  }
  function priorityBadge(school) {
    const p = priorityOf(school);
    if (p.tier === 1) return '<span class="badge badge-p1" title="' + esc(p.label) + '">首选 · 北京985</span>';
    if (p.tier === 2) return '<span class="badge badge-p2" title="' + esc(p.label) + '">首选 · 湖南985</span>';
    if (p.tier === 3) return '<span class="badge badge-p3" title="' + esc(p.label) + '">指定院校</span>';
    return '';
  }

  // ---------- 页面骨架 ----------
  function mountLayout(opts) {
    opts = opts || {};
    renderNav();
    const ft = document.getElementById('footer');
    if (ft) {
      ft.innerHTML = '保研工作台 · 本地自用 · 最后整理 ' + (window.CONFIG ? window.CONFIG.updated : '') +
        ' · 官方信息以各校/省委组织部原文为准 · <a href="README.html">使用说明</a>';
    }
    Bridge.detect().then(function (ok) {
      const tag = document.getElementById('modeTag');
      if (tag) {
        if (ok) {
          tag.textContent = '本地服务已连接';
          tag.style.color = '#2e7d5b';
          document.body.classList.add('bridge-on');
        } else {
          tag.innerHTML = '静态模式 · 双击 <b>启动网站.bat</b> 后可上传 / 打开文件夹';
        }
      }
      const ev = new CustomEvent('bridge-ready', { detail: { available: ok } });
      document.dispatchEvent(ev);
    });
  }

  window.APP = {
    NAV, Bridge, getStore, setStore, toggleCheck, isChecked,
    esc, qs, fmtDate, schoolKey, daysUntil, tierBadge, flagBadges, mountLayout,
    priorityOf, priorityBadge,
  };

  document.addEventListener('DOMContentLoaded', function () {
    if (document.body.dataset.layout !== 'none') mountLayout();
  });
})();
