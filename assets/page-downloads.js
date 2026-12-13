/* 官方文件下载页 */
(function () {
  'use strict';
  const A = window.APP;

  function humanSize(n) {
    if (!n) return '';
    if (n < 1024) return n + ' B';
    if (n < 1024 * 1024) return (n / 1024).toFixed(1) + ' KB';
    return (n / 1024 / 1024).toFixed(1) + ' MB';
  }

  function render() {
    const D = window.DOWNLOADS || [];
    const L = window.LOCAL_FILES || {};
    let html = D.map(function (g) {
      const files = g.files.map(function (f) {
        return '<div class="flex" style="justify-content:space-between;gap:12px;padding:8px 0;border-bottom:1px dashed var(--line)">' +
          '<a href="' + encodeURI(f.path) + '" target="_blank" class="small">' + A.esc(f.name) + '</a>' +
          '<span class="small muted mono right">' + humanSize(f.size) + ' · ' + A.esc(f.mtime) + '</span></div>';
      }).join('');
      return '<section class="section"><div class="section-head"><h2>' + A.esc(g.name) + '</h2>' +
        '<span class="sub">' + A.esc(g.desc) + '</span>' +
        '<a class="more small" href="' + A.esc(g.src) + '" target="_blank" rel="noopener">云端原文 ↗</a></div>' +
        '<div class="card">' + (files || '<p class="muted small">暂无文件</p>') + '</div></section>';
    }).join('');

    // 各校通知附件（自动抓取并下载）
    const schools = Object.keys(L).sort(function (a, b) { return a.localeCompare(b, 'zh'); });
    const cards = schools.map(function (name) {
      const files = L[name];
      const rows = files.slice(0, 8).map(function (f) {
        return '<div class="flex" style="justify-content:space-between;gap:10px;padding:5px 0">' +
          '<a class="small" href="' + encodeURI(f.path) + '" target="_blank">📄 ' + A.esc(f.name) + '</a>' +
          '<span class="small muted mono">' + humanSize(f.size) + '</span></div>';
      }).join('');
      return '<div class="card"><div class="flex" style="justify-content:space-between;align-items:center">' +
        '<a href="school.html?name=' + encodeURIComponent(name) + '" style="font-weight:600">' + A.esc(name) + '</a>' +
        '<span class="badge">' + files.length + ' 个文件</span></div>' + rows +
        (files.length > 8 ? '<div class="small muted">…还有 ' + (files.length - 8) + ' 个</div>' : '') + '</div>';
    }).join('');
    if (cards) {
      html += '<section class="section"><div class="section-head"><h2>各校已下载的官方通知附件</h2>' +
        '<span class="sub">从各校研究生院通知页自动抓取并校验过文件头，可直接打开</span></div>' +
        '<div class="grid grid-3">' + cards + '</div></section>';
    }

    // 模板同步审计
    const TS = (window.TEMPLATE_STATUS || {}).schools || {};
    const names = Object.keys(TS);
    if (names.length) {
      const groups = {};
      names.forEach(function (n) {
        const k = TS[n].state.split('（')[0];
        (groups[k] = groups[k] || []).push(n);
      });
      const order = ['已同步', '部分需验证码', '需验证码', '有附件但下载失败', '通知页无附件', '无近两年通知'];
      const rows = order.filter(function (k) { return groups[k]; }).map(function (k) {
        return '<div class="flex" style="gap:12px;padding:9px 0;border-bottom:1px dashed var(--line);align-items:flex-start">' +
          '<span class="badge ' + (k === '已同步' ? 'badge-ok' : (k === '通知页无附件' || k === '无近两年通知' ? '' : 'badge-warn')) + '">' +
          k + ' ' + groups[k].length + '</span>' +
          '<span class="small">' + groups[k].map(function (n) {
            return '<a href="school.html?name=' + encodeURIComponent(n) + '">' + A.esc(n) + '</a>' +
              (TS[n].local || TS[n].remote ? '<span class="muted">(' + (TS[n].local || 0) + (TS[n].remote ? '+' + TS[n].remote + '需验证码' : '') + ')</span>' : '');
          }).join('、') + '</span></div>';
      }).join('');
      html += '<section class="section"><div class="section-head"><h2>各校模板同步情况</h2>' +
        '<span class="sub">全量审计 ' + A.esc((window.TEMPLATE_STATUS || {}).auditedAt || '') +
        '：逐校打开通知页，看附件有没有、下没下来</span></div><div class="card">' + rows +
        '<p class="hint mt-8">「已同步」= 附件已下到本机；「需验证码」= 官网防盗链，需你在浏览器输验证码下载；「通知页无附件」= 该校公告是纯文本或正文 PDF，没有额外表格。</p></div></section>';
    }
    document.getElementById('dlGroups').innerHTML = html;
  }

  document.addEventListener('DOMContentLoaded', render);
})();
