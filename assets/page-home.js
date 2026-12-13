/* 首页 */
(function () {
  'use strict';
  const A = window.APP;

  function renderHero() {
    const y27 = window.XD.years.find(function (y) { return y.year === 2027; });
    const chips = [
      ['45 所', 'A 类 · 硕士起 · 省直 100 人'],
      ['147 所', 'B 类 · 本科起 · 市州直 300 人'],
      [y27.directional + ' 人', '2027 定向选调总名额'],
      [window.SCHOOLS.length + ' 所', '院校库收录'],
    ];
    document.getElementById('heroMeta').innerHTML = chips.map(function (c) {
      return '<div class="hero-chip"><b>' + c[0] + '</b>' + c[1] + '</div>';
    }).join('');
    document.getElementById('cycleLabel').textContent = window.CONFIG.cycle.label;
  }

  function renderTimeline() {
    const c = window.CONFIG.cycle;
    const items = [
      { d: '2027.03—05', t: '材料储备', s: '成绩单、排名、六级、推荐信、个人陈述各就各位', href: 'materials.html' },
      { d: c.xlyMonths.replace(/-/g, '—'), t: '夏令营', s: '关注目标院校研究生院/学院通知，报名+参营，争优秀营员', href: 'schools.html' },
      { d: c.ytmMonths.replace(/-/g, '—'), t: '预推免', s: '各校自有系统报名，节奏极快，提前准备复试材料', href: 'materials.html' },
      { d: '2027.09 下旬', t: '推免服务系统开放', s: '注册、缴费、填志愿、确认复试与待录取', href: 'systems.html' },
      { d: '研究生毕业年 9 月', t: '湖南选调报名', s: 'A 类需硕士+党员；B 类本科起，党员或学生干部', href: 'xuandiao.html' },
    ];
    document.getElementById('timeline').innerHTML = items.map(function (i, idx) {
      return '<li class="' + (idx === 0 ? 'now' : '') + '">' +
        '<div class="t-date">' + A.esc(i.d) + '</div>' +
        '<div class="t-title"><a href="' + i.href + '">' + A.esc(i.t) + '</a></div>' +
        '<div class="t-desc">' + A.esc(i.s) + '</div></li>';
    }).join('');
  }

  function renderXdCompare() {
    const y27 = window.XD.years.find(function (y) { return y.year === 2027; });
    const y26 = window.XD.years.find(function (y) { return y.year === 2026; });
    const rows = [
      ['项目', '2027 年（最新）', '2026 年'],
      ['定向总人数', y27.directional + ' 人', y26.directional + ' 人'],
      ['A 类', y27.A.schools + ' 所 · ' + y27.A.edu + ' · ' + y27.A.quota + ' 人', (y26.A.schools) + ' 所 · ' + y26.A.edu + ' · 100 人'],
      ['B 类', y27.B.schools + ' 所 · ' + y27.B.edu + ' · ' + y27.B.quota + ' 人', '无独立 B 类'],
      ['常规选调', y27.regular + ' 人', y26.regular + ' 人'],
      ['党员要求', 'A 类必须；B 类党员或学生干部', '必须党员'],
      ['专业目录', '有《专业指导目录》（11 大类）', '未随公告发布',
      ],
    ];
    document.getElementById('xdCompare').innerHTML = rows.map(function (r, i) {
      const tag = i === 0 ? 'th' : 'td';
      const cells = r.map(function (c, j) {
        return '<' + tag + (j === 1 && i > 0 ? ' style="color:#8a6420;font-weight:600"' : '') + '>' + A.esc(c) + '</' + tag + '>';
      }).join('');
      return '<tr>' + cells + '</tr>';
    }).join('');
  }

  function renderFocus() {
    const names = window.CONFIG.focusSchools;
    const list = names.map(function (n) {
      return window.SCHOOLS.find(function (s) { return s.name === n; });
    }).filter(Boolean);
    document.getElementById('focusGrid').innerHTML = list.map(function (s) {
      return '<a class="card hover school-card" href="school.html?name=' + encodeURIComponent(s.name) + '" style="color:inherit">' +
        '<div class="top"><div><div class="name">' + A.esc(s.name) + '</div>' +
        '<div class="meta">' + A.esc(s.province) + ' · ' + A.esc(s.city) + ' · ' + A.esc(s.region) + '</div></div></div>' +
        '<div class="badges">' + A.flagBadges(s) + '</div>' +
        '<div class="foot"><span class="btn btn-sm">查看详情与材料窗口</span></div>' +
        '</a>';
    }).join('');
  }

  function renderQuick() {
    const items = [
      { t: '国家推免服务系统', d: 'yz.chsi.com.cn/tm', u: 'https://yz.chsi.com.cn/tm' },
      { t: '湖南人事考试网', d: '选调报名入口', u: 'https://rst.hunan.gov.cn/rst/hnrsksw/rskswsy.html' },
      { t: '湖师大研究生院', d: '本校推免章程/专业目录', u: 'https://yjsy.hunnu.edu.cn/' },
      { t: '红星网', d: '选调公告原文', u: 'https://www.hxw.gov.cn/' },
    ];
    document.getElementById('quickGrid').innerHTML = items.map(function (i) {
      return '<a class="card hover" href="' + i.u + '" target="_blank" rel="noopener" style="color:inherit">' +
        '<h3>' + A.esc(i.t) + ' ↗</h3><p class="hint mono">' + A.esc(i.d) + '</p></a>';
    }).join('');
  }

  document.addEventListener('DOMContentLoaded', function () {
    renderHero(); renderTimeline(); renderXdCompare(); renderFocus(); renderQuick();
  });
})();
