/* 湖南选调专页 */
(function () {
  'use strict';
  const A = window.APP;
  const XD = window.XD;
  const Y27 = XD.years.find(function (y) { return y.year === 2027; });
  const Y26 = XD.years.find(function (y) { return y.year === 2026; });

  // 专业名 -> [{cat, sub, kind, major}]
  const MAJOR_INDEX = [];
  XD.catalog.forEach(function (c) {
    c.items.forEach(function (it) {
      it.grad.forEach(function (m) { MAJOR_INDEX.push({ cat: c.cat, sub: it.sub, kind: '研究生', major: m }); });
      it.bachelor.forEach(function (m) { MAJOR_INDEX.push({ cat: c.cat, sub: it.sub, kind: '本科', major: m }); });
    });
  });

  function hero() {
    const chips = [
      [Y27.directional + ' 人', '2027 定向选调'],
      [Y27.A.quota + ' 人', 'A 类 省直（' + Y27.A.edu + '）'],
      [Y27.B.quota + ' 人', 'B 类 市州直（' + Y27.B.edu + '）'],
      [Y27.regular + ' 人', '常规选调'],
    ];
    document.getElementById('heroMeta').innerHTML = chips.map(function (c) {
      return '<div class="hero-chip"><b>' + c[0] + '</b>' + c[1] + '</div>';
    }).join('');
  }

  // ---------- 匹配器 ----------
  function initDatalist() {
    const names = Array.from(new Set(MAJOR_INDEX.map(function (m) { return m.major; })));
    document.getElementById('majorList').innerHTML = names.map(function (n) { return '<option value="' + A.esc(n) + '">'; }).join('');
  }

  function postsMatching(sub, cat, kindWanted) {
    const res = [];
    ['A', 'B', '常规'].forEach(function (k) {
      if (kindWanted && k !== kindWanted) return;
      (XD.posts[k] || []).forEach(function (p) {
        const req = p.major || '';
        // 命中：不限 / 直接点名学科名 / 点名大类
        const hitUnlimited = req.indexOf('不限') >= 0;
        const hitSub = sub && req.indexOf(sub) >= 0;
        const hitCat = cat && req.indexOf(cat) >= 0;
        if (hitUnlimited || hitSub || hitCat) {
          res.push({ post: p, why: hitUnlimited ? '不限专业' : (hitSub ? '点名「' + sub + '」' : '点名「' + cat + '」') });
        }
      });
    });
    return res;
  }

  function renderMatch() {
    const q = document.getElementById('majorInput').value.trim();
    const out = document.getElementById('matchOut');
    if (!q) { out.innerHTML = '<p class="muted small">输入或选择一个专业开始查询。</p>'; return; }
    const typeSel = document.getElementById('typeSel').value;
    const exact = MAJOR_INDEX.filter(function (m) { return m.major === q && (!typeSel || m.kind === typeSel); });
    const fuzzy = MAJOR_INDEX.filter(function (m) { return m.major !== q && m.major.indexOf(q) >= 0 && (!typeSel || m.kind === typeSel); });

    let html = '';
    if (!exact.length && !fuzzy.length) {
      html += '<div class="notice red"><b>「' + A.esc(q) + '」未收录在 2027 年《专业指导目录》中。</b>' +
        '按目录说明第三条，未列入的专业能否报相近岗位，由湖南省委组织部根据所学课程认定，建议报名前电话确认（0731-81123373）。</div>';
      out.innerHTML = html;
      return;
    }
    const rows = exact.length ? exact : fuzzy;
    html += rows.map(function (m) {
      const hits = postsMatching(m.sub, m.cat, '');
      const byKind = { A: [], B: [], '常规': [] };
      hits.forEach(function (h) { byKind[h.post.kind].push(h); });
      const sum = function (arr) { return arr.reduce(function (n, h) { return n + (h.post.num || 0); }, 0); };
      return '<div style="padding:14px 0;border-bottom:1px dashed var(--line)">' +
        '<div class="flex wrap-gap" style="align-items:center;gap:8px">' +
        '<span class="badge badge-ok">' + A.esc(m.kind) + '</span>' +
        '<b style="font-size:16px">' + A.esc(m.major) + '</b>' +
        '<span class="muted small">属于</span>' +
        '<span class="badge">' + A.esc(m.cat) + '</span><span class="muted small">›</span><span class="badge">' + A.esc(m.sub) + '</span>' +
        '<span class="right small muted">' + A.esc(m.kind === '研究生' ? '研究生目录' : '本科目录') + '</span></div>' +
        '<div class="grid grid-3 mt-16">' +
        cardKind('A 类 · 省直', 'badge-a', byKind.A, sum(byKind.A)) +
        cardKind('B 类 · 市州直', 'badge-b', byKind.B, sum(byKind.B)) +
        cardKind('常规选调', '', byKind['常规'], sum(byKind['常规'])) +
        '</div></div>';
    }).join('');
    out.innerHTML = html;
  }

  function cardKind(title, badge, hits, totalNum) {
    if (!hits.length) {
      return '<div class="card" style="padding:14px"><div class="small muted">' + title + '</div><div class="stat mt-8"><b>0</b><span class="small muted">个可报岗位</span></div></div>';
    }
    const list = hits.slice(0, 6).map(function (h) {
      return '<li class="small" style="padding:2px 0">' + A.esc(h.post.name) + ' <span class="muted">· 招 ' + (h.post.num || '?') + ' 人 · ' + A.esc(h.post.edu) + '</span></li>';
    }).join('');
    return '<div class="card" style="padding:14px">' +
      '<div class="small muted">' + title + (badge ? ' <span class="badge ' + badge + '">' + hits.length + ' 岗</span>' : '') + '</div>' +
      '<div class="stat mt-8"><b>' + hits.length + '</b><span class="small muted">个可报岗位 · 共 ' + totalNum + ' 人</span></div>' +
      '<ul style="padding-left:16px;margin:8px 0 0">' + list + '</ul>' +
      (hits.length > 6 ? '<div class="small muted mt-8">…还有 ' + (hits.length - 6) + ' 个</div>' : '') +
      '</div>';
  }

  // ---------- 名单 ----------
  function renderLists() {
    const schools = window.SCHOOLS;
    const a = XD.schoolsA45.map(function (n) { return schools.find(function (s) { return s.name === n; }) || { name: n, tier: '双一流', province: '', inA45: true }; });
    const b = XD.schoolsB147.map(function (n) { return schools.find(function (s) { return s.name === n; }) || { name: n, tier: '双一流', province: '' }; });
    const tierOrder = { '985': 0, '211': 1, '双一流': 2 };
    a.sort(function (x, y) { return tierOrder[x.tier] - tierOrder[y.tier] || (x.province || '').localeCompare(y.province || '', 'zh'); });
    b.sort(function (x, y) { return tierOrder[x.tier] - tierOrder[y.tier] || (x.province || '').localeCompare(y.province || '', 'zh'); });

    function chips(list) {
      let html = ''; let curTier = null;
      list.forEach(function (s) {
        if (s.tier !== curTier) {
          if (curTier !== null) html += '</div>';
          curTier = s.tier;
          const cnt = list.filter(function (x) { return x.tier === curTier; }).length;
          html += '<div class="small muted mt-8" style="margin:10px 0 6px">' + curTier + '（' + cnt + '）</div><div class="chip-group">';
        }
        html += '<a class="chip" style="text-decoration:none" href="school.html?name=' + encodeURIComponent(s.name) + '">' +
          A.esc(s.name) + (s.province ? '<span class="muted small" style="margin-left:4px">' + A.esc(s.province) + '</span>' : '') + '</a>';
      });
      return html + '</div>';
    }
    document.getElementById('listA45').innerHTML = chips(a);
    document.getElementById('listB147').innerHTML = chips(b);
  }

  // ---------- 资格条件 ----------
  function renderConditions() {
    const items = [
      { t: 'A 类：45 所高校的硕士研究生及以上', d: '本科 45 所内不能报 A 类（2027 年起 B 类放开到本科）' },
      { t: 'A 类必须是中共党员（含预备党员）', d: '截止日期为公告发布日 2026-09-18' },
      { t: 'B 类：147 所高校本科及以上', d: '党员，或担任学生干部满一学年（截至 2027-07-31）' },
      { t: '毕业时间：2027 年 1 月 1 日—7 月 31 日取得双证', d: '不能在规定时限取得毕业证/学位证一律取消资格' },
      { t: '年龄：本科 2002 年 9 月及以后 / 硕士 1998 年 9 月及以后 / 博士 1994 年 9 月及以后', d: '有参军经历可放宽 2 岁' },
      { t: '每名考生限报 1 个岗位', d: '不同市州、不同岗位之间不互相调剂，选岗要慎重' },
    ];
    document.getElementById('condList').innerHTML = items.map(function (i) {
      return '<li><div class="item-main"><b>' + A.esc(i.t) + '</b><div class="desc">' + A.esc(i.d) + '</div></div></li>';
    }).join('');
  }

  function renderCompare() {
    const rows = [
      ['项目', '2027 年', '2026 年'],
      ['定向总人数', Y27.directional + ' 人', Y26.directional + ' 人'],
      ['A 类', '45 所 · 硕士起 · 省直 ' + Y27.A.quota + ' 人', '45 所 · 硕士起 · A 类省直 100 人'],
      ['B 类', '147 所 · 本科起 · 市州直 ' + Y27.B.quota + ' 人', '45 所 · 硕士起 · B 类市州直 200 人'],
      ['常规选调', Y27.regular + ' 人', Y26.regular + ' 人'],
      ['专业要求', '附《专业指导目录》11 大类，岗位逐一点名', '公告未附专业目录'],
      ['笔试时间', '2026-10-11', '2025-11-16'],
      ['一次性补助', '3 万元', '硕士 4 万 / 博士 6 万'],
    ];
    document.getElementById('compareTable').innerHTML = rows.map(function (r, i) {
      const tag = i === 0 ? 'th' : 'td';
      return '<tr>' + r.map(function (c, j) {
        return '<' + tag + (j === 1 && i > 0 ? ' style="color:#8a6420;font-weight:600"' : '') + '>' + A.esc(c) + '</' + tag + '>';
      }).join('') + '</tr>';
    }).join('');
  }

  // ---------- 岗位表 ----------
  function renderPosts() {
    const kind = document.getElementById('postKind').value;
    const q = (document.getElementById('postQ').value || '').trim();
    const preset = document.getElementById('postMajorPreset').value;
    let list = (XD.posts[kind] || []).slice();
    if (q) list = list.filter(function (p) { return (p.name + ' ' + p.major).indexOf(q) >= 0; });
    if (preset) list = list.filter(function (p) { return (p.major || '').indexOf(preset) >= 0; });
    document.getElementById('postCount').textContent = '共 ' + list.length + ' 个岗位，合计 ' +
      list.reduce(function (n, p) { return n + (p.num || 0); }, 0) + ' 人';
    const head = '<thead><tr><th>岗位</th><th>学历</th><th>专业要求</th><th class="num">人数</th><th>其他要求</th></tr></thead>';
    const body = list.map(function (p) {
      return '<tr><td><b>' + A.esc(p.name) + '</b></td><td class="small">' + A.esc(p.edu) +
        (p.gender && p.gender !== '不限' ? '<br><span class="muted">' + A.esc(p.gender) + '</span>' : '') +
        '</td><td class="small">' + A.esc(p.major) + '</td><td class="num">' + (p.num || '') + '</td>' +
        '<td class="small muted">' + A.esc((p.other || p.qual || '').slice(0, 80)) + '</td></tr>';
    }).join('');
    document.getElementById('postTable').innerHTML = head + '<tbody>' + (body || '<tr><td colspan="5" class="empty">没有匹配的岗位</td></tr>') + '</tbody>';
  }

  // ---------- 附件 ----------
  function renderAttachments() {
    document.getElementById('attGrid').innerHTML = XD.years.map(function (y) {
      const links = y.attachments.map(function (a) {
        return '<li style="padding:4px 0"><a class="mono small" href="' + encodeURIComponent(a.local).replace(/%2F/g, '/') + '" target="_blank">' +
          A.esc(a.name) + '</a></li>';
      }).join('');
      return '<div class="card"><h3>' + y.year + ' 年选调生（' + A.fmtDate(y.pubDate) + ' 发布）</h3>' +
        '<div class="btn-row"><a class="btn btn-sm btn-primary" href="' + A.esc(y.url) + '" target="_blank" rel="noopener">定向选调公告原文 ↗</a>' +
        (y.regularUrl ? '<a class="btn btn-sm" href="' + A.esc(y.regularUrl) + '" target="_blank" rel="noopener">常规选调公告 ↗</a>' : '') + '</div>' +
        '<ul style="padding-left:18px;margin:12px 0 0" class="small">' + links + '</ul>' +
        '<div class="notice mt-16 small">' + A.esc(y.note) + '</div></div>';
    }).join('');
  }

  document.addEventListener('DOMContentLoaded', function () {
    hero(); initDatalist(); renderLists(); renderConditions(); renderCompare(); renderPosts(); renderAttachments();
    renderMatch();
    document.getElementById('btnMatch').addEventListener('click', renderMatch);
    document.getElementById('majorInput').addEventListener('keydown', function (e) { if (e.key === 'Enter') renderMatch(); });
    document.getElementById('typeSel').addEventListener('change', function () { if (document.getElementById('majorInput').value) renderMatch(); });
    ['postKind', 'postMajorPreset'].forEach(function (id) { document.getElementById(id).addEventListener('change', renderPosts); });
    document.getElementById('postQ').addEventListener('input', renderPosts);
    // 预填教育技术学，直接展示用户最关心的结论
    document.getElementById('majorInput').value = '教育技术学';
    renderMatch();
  });
})();
