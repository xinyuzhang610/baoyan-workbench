/* 院校详情页 */
(function () {
  'use strict';
  const A = window.APP;
  const name = A.qs('name') || '';
  const school = (window.SCHOOLS || []).find(function (s) { return s.name === name; });
  let curStage = window.STAGES[0].id;

  if (!school) {
    document.addEventListener('DOMContentLoaded', function () {
      document.getElementById('head').innerHTML = '<div class="notice red">没找到学校：' + A.esc(name) + '，<a href="schools.html">回院校库</a>。</div>';
    });
    return;
  }

  const LINK = (window.SCHOOL_LINKS || {})[name] || {};
  const DOCS = (window.SCHOOL_DOCS || {})[name] || [];
  const LOCAL = (window.LOCAL_FILES || {})[name] || [];

  function wsPath(sub) {
    const root = '院校\\' + school.name;
    return sub ? root + '\\' + sub : root;
  }
  function linkBtn(url, text, primary) {
    return '<a class="btn ' + (primary ? 'btn-primary ' : '') + 'btn-sm" href="' + A.esc(url) + '" target="_blank" rel="noopener">' + A.esc(text) + ' ↗</a>';
  }
  function yearOf(s) {
    const m = String(s).match(/(20\d{2})/);
    return m ? m[1] : '其他';
  }

  // ================= 头部 =================
  function renderHead() {
    document.getElementById('head').innerHTML =
      '<div class="section-head" style="margin-top:0">' +
      '<h2 style="font-size:26px">' + A.esc(school.name) + '</h2>' +
      '<span class="sub">' + A.esc(school.province) + ' · ' + A.esc(school.city) + ' · ' + A.esc(school.region) + '</span>' +
      '<a class="more btn btn-sm" href="schools.html">← 回院校库</a></div>' +
      '<div class="flex wrap-gap">' + A.priorityBadge(school) + A.flagBadges(school) +
      (LINK.status ? ' <span class="badge ' + (LINK.status === '已确认' ? 'badge-ok' : 'badge-warn') + '">官网 ' + A.esc(LINK.status) + '</span>' : '') +
      (school.eduTech ? ' <span class="badge badge-ok">' + A.esc(school.eduTech) + '</span>' : '') +
      '</div>';
    document.title = school.name + ' · 保研工作台';
  }

  // ================= 填报系统 =================
  function renderSysBox() {
    const rows = [];
    // 1. 学校自有报名/预报名系统
    if (LINK.predoc) {
      rows.push({ t: '本校接收推免生预报名系统', d: '学校自己的预报名入口，9 月开放', u: LINK.predoc, main: true });
    }
    if (LINK.tms && LINK.tms !== LINK.notice) {
      rows.push({ t: '推免生报名 / 通知专栏', d: '学校推免报名与复试安排', u: LINK.tms });
    }
    // 2. 国家系统
    rows.push({ t: '教育部 · 推免服务系统', d: '全国统一填报志愿、确认复试/待录取（必用）', u: 'https://yz.chsi.com.cn/tm', main: true });
    rows.push({ t: '学信网 · 学籍在线验证报告', d: '选调与推免都要用，可提前下载', u: 'https://www.chsi.com.cn/' });
    // 3. 湖南选调
    rows.push({ t: '湖南人事考试网 · 选调报名', d: '湖南定向/常规选调统一报名入口', u: 'https://rst.hunan.gov.cn/rst/hnrsksw/rskswsy.html' });

    document.getElementById('sysBox').innerHTML = rows.map(function (r) {
      return '<div class="flex" style="justify-content:space-between;gap:12px;align-items:center;padding:11px 0;border-bottom:1px dashed var(--line)">' +
        '<div><div style="font-weight:600">' + A.esc(r.t) + (r.main ? ' <span class="badge badge-a">主入口</span>' : '') + '</div>' +
        '<div class="small muted">' + A.esc(r.d) + '</div></div>' +
        linkBtn(r.u, '打开', r.main) + '</div>';
    }).join('') +
      '<div class="notice blue mt-16 small">学校自有系统链接如已失效，去「官方入口 → 推免/通知公告」看当年通知里的最新地址。</div>';
  }

  // ================= 官方入口 =================
  function renderLinks() {
    const items = [
      ['研究生招生网', LINK.url || school.url, 'url'],
      ['推免 / 通知公告', LINK.notice, 'notice'],
      ['夏令营通知', LINK.xly, 'xly'],
      ['招生专业目录', LINK.catalog, 'catalog'],
    ].filter(function (i) { return i[1]; });
    const ST = (window.LINK_STATUS || {})[school.name] || {};
    let html = items.map(function (i) {
      const st = ST[i[2]];
      let badge = '';
      if (st) {
        if (st.verdict === '正常') badge = '<span class="badge badge-ok" title="' + A.esc(st.detail) + '">已核验</span>';
        else if (st.verdict === '偏旧') badge = '<span class="badge badge-warn" title="' + A.esc(st.detail) + '">内容偏旧</span>';
        else if (st.verdict === '可疑') badge = '<span class="badge badge-warn" title="' + A.esc(st.detail) + '">待人工确认</span>';
        else badge = '<span class="badge badge-warn">打不开</span>';
      }
      return '<div class="flex" style="justify-content:space-between;gap:12px;padding:9px 0;border-bottom:1px dashed var(--line)">' +
        '<span>' + A.esc(i[0]) + ' ' + badge + '</span><a class="mono small" href="' + A.esc(i[1]) + '" target="_blank" rel="noopener">打开 ↗</a></div>';
    }).join('');
    html += '<div class="btn-row mt-16">' +
      '<a class="btn btn-sm" target="_blank" rel="noopener" href="https://www.baidu.com/s?wd=' +
      encodeURIComponent(school.name + ' 推免 夏令营 通知') + '">站外搜索该校通知</a>' +
      '<a class="btn btn-sm" target="_blank" rel="noopener" href="https://yz.chsi.com.cn/sch/">研招网院校库</a></div>';

    // 存疑/偏旧的提示
    const problems = Object.keys(ST).filter(function (k) { return ST[k].verdict !== '正常'; });
    let extra = '';
    if (problems.length) {
      extra = '<div class="notice mt-16 small">' + problems.map(function (k) {
        const label = { notice: '推免/通知公告', xly: '夏令营', url: '研究生招生网' }[k] || k;
        return '<div><b>' + label + '：</b>' + A.esc(ST[k].detail) +
          (ST[k].verdict === '可疑' ? '（浏览器可能正常，只是本机抓不到）' : '') + '</div>';
      }).join('') + '<div class="muted" style="margin-top:6px">核验时间 2026-11-03 · 页面按关键词自动判断，建议点开再确认一次</div></div>';
    }
    document.getElementById('links').innerHTML = html;
    const noteHtml = (LINK.note ? '<div class="notice mt-16 small">' + A.esc(LINK.note) + '</div>' : '');
    document.getElementById('linkNote').innerHTML = extra + noteHtml;
  }

  // ================= 历年通知与文件（年份 → 阶段 → 时间线） =================
  const STAGE_ORDER = ['冬令营', '春令营', '夏令营', '推免办法', '预报名', '复试', '拟录取公示', '其他'];

  function renderDocs() {
    const byYear = {};          // year -> stage -> [item]
    const seenNotice = new Set();
    const shownPaths = new Set();

    function push(y, stage, item) {
      y = y || '其他';
      byYear[y] = byYear[y] || {};
      byYear[y][stage] = byYear[y][stage] || [];
      byYear[y][stage].push(item);
    }

    DOCS.forEach(function (d) {
      const key = (d.title || '').replace(/\s/g, '');
      if (seenNotice.has(key)) return;
      seenNotice.add(key);
      (d.attachments || []).forEach(function (a) { shownPaths.add(a.local); });
      push(d.year || yearOf(d.title), d.stage || '其他', { kind: 'notice', data: d });
    });
    LOCAL.forEach(function (f) {
      if (shownPaths.has(f.path)) return;
      push(f.year || yearOf(f.group || f.path || f.name), f.stage || '其他', { kind: 'file', data: f });
    });

    const years = Object.keys(byYear).sort(function (a, b) {
      if (a === '其他') return 1;
      if (b === '其他') return -1;
      return Number(b) - Number(a);
    });

    if (!years.length) {
      document.getElementById('docsBox').innerHTML =
        '<div class="card"><p class="muted small">这所学校暂时没有抓到可归档的历年通知（栏目结构差异或需要登录）。' +
        '可以点上面「推免 / 通知公告」自己翻，翻到后把文件放进本机的 <span class="mono">01_官方文件</span>，这里会自动按年份归档。</p></div>';
      document.getElementById('docsCount').textContent = '';
      return;
    }

    document.getElementById('docsCount').textContent =
      '共 ' + DOCS.length + ' 条通知 · ' + LOCAL.length + ' 个本机文件 · 聚焦近 3 年';

    const RECENT = 3;                       // 只重点展示最近 3 年
    const numericYears = years.filter(function (y) { return y !== '其他'; });
    const recentYears = numericYears.slice(0, RECENT);
    const olderYears = numericYears.slice(RECENT);
    const otherYears = years.filter(function (y) { return y === '其他'; });

    function renderYear(y, isLatest, openAttr) {
      const shownAtt = new Set();     // 同一文件只挂在一个通知下，避免重复
      const stages = byYear[y];
      const nNotice = STAGE_ORDER.reduce(function (n, s) { return n + ((stages[s] || []).filter(function (i) { return i.kind === 'notice'; })).length; }, 0);
      const nFile = STAGE_ORDER.reduce(function (n, s) { return n + ((stages[s] || []).filter(function (i) { return i.kind === 'file'; })).length; }, 0);
      const body = STAGE_ORDER.filter(function (s) { return (stages[s] || []).length; }).map(function (s) {
        const items = stages[s].slice().sort(function (a, b) {
          const da = a.data.published || a.data.mtime || '';
          const db = b.data.published || b.data.mtime || '';
          return String(db).localeCompare(String(da));
        });
        const rows = items.map(function (i) {
          if (i.kind === 'file') {
            const f = i.data;
            return '<div class="stage-item"><div class="row">' +
              '<a class="small" href="' + encodeURI(f.path) + '" target="_blank">📄 ' + A.esc(f.name) + '</a>' +
              '<span class="date">' + (f.size ? (f.size / 1024).toFixed(0) + ' KB' : '') + '</span></div></div>';
          }
          const d = i.data;
          const atts = (d.attachments || []).filter(function (a) {
            if (shownAtt.has(a.local)) return false;
            shownAtt.add(a.local);
            return true;
          }).map(function (a) {
            return '<a class="chip" style="text-decoration:none" href="' + encodeURI(a.local) + '" target="_blank">📎 ' + A.esc(a.name) + '</a>';
          }).join('');
          return '<div class="stage-item"><div class="row">' +
            '<a href="' + A.esc(d.url) + '" target="_blank" rel="noopener">' + A.esc(d.title) + ' ↗</a>' +
            '<span class="date">' + A.esc(d.published || '') + '</span></div>' +
            (atts ? '<div class="chip-group mt-8"><span class="small muted">本机已存附件：</span>' + atts + '</div>' : '') +
            '</div>';
        }).join('');
        return '<div class="stage-group"><div class="stage-head">' + A.esc(s) + ' <span class="n">' + items.length + ' 条</span></div>' + rows + '</div>';
      }).join('');
      return '<details class="year-block' + (isLatest ? ' latest' : '') + '"' + (openAttr ? ' open' : '') + '>' +
        '<summary>' + y + ' 年 <span class="small muted" style="font-weight:400">' + nNotice + ' 条通知 · ' + nFile + ' 个本机文件</span></summary>' +
        '<div class="year-body">' +
        '<div class="btn-row" style="padding:10px 0"><button class="btn btn-sm" data-open="' + A.esc(wsPath('01_官方文件')) + '">打开该校官方文件夹</button>' +
        '<span class="small muted">时间线：夏令营 → 推免办法 → 预报名 → 复试 → 拟录取公示</span></div>' +
        (body || '<div class="empty-stage">该年份暂无归档条目</div>') +
        '</div></details>';
    }

    let html = recentYears.map(function (y, i) { return renderYear(y, i === 0, i === 0); }).join('');

    if (olderYears.length) {
      const inner = olderYears.map(function (y) {
        const stages = byYear[y];
        const n = STAGE_ORDER.reduce(function (k, s) { return k + (stages[s] || []).length; }, 0);
        const body = STAGE_ORDER.filter(function (s) { return (stages[s] || []).length; }).map(function (s) {
          const rows = stages[s].map(function (i) {
            if (i.kind === 'file') {
              return '<div class="stage-item"><div class="row"><a class="small" href="' + encodeURI(i.data.path) + '" target="_blank">📄 ' + A.esc(i.data.name) + '</a><span class="date">' + (i.data.size ? (i.data.size / 1024).toFixed(0) + ' KB' : '') + '</span></div></div>';
            }
            const d = i.data;
            return '<div class="stage-item"><div class="row"><a class="small" href="' + A.esc(d.url) + '" target="_blank" rel="noopener">' + A.esc(d.title) + ' ↗</a><span class="date">' + A.esc(d.published || '') + '</span></div></div>';
          }).join('');
          return '<div class="stage-group"><div class="stage-head">' + A.esc(s) + ' <span class="n">' + stages[s].length + ' 条</span></div>' + rows + '</div>';
        }).join('');
        return '<div style="margin-top:10px"><div class="small" style="font-weight:700">' + y + ' 年（' + n + ' 条）</div>' + body + '</div>';
      }).join('');
      html += '<details class="year-block"><summary>更早年份 <span class="small muted" style="font-weight:400">' +
        olderYears.length + ' 个年份 · 仅供参考（政策已变）</span></summary><div class="year-body">' + inner + '</div></details>';
    }
    if (otherYears.length) {
      html += otherYears.map(function (y) { return renderYear(y, false, false); }).join('');
    }

    document.getElementById('docsBox').innerHTML = html;

    document.querySelectorAll('#docsBox [data-open]').forEach(function (b) {
      b.addEventListener('click', function (e) { e.preventDefault(); openFolder(b.getAttribute('data-open')); });
    });
  }

  // ================= 本校材料准备与提交（工作区 + 清单合并） =================
  const MSPEC = window.MATERIAL_SPEC || [];
  const SMAT = (window.SCHOOL_MATERIALS || {})[school.name] || { templates: [], checklist: [] };
  const REQ = (window.SCHOOL_REQUIREMENTS || {})[school.name] || [];
  let submitFiles = [];
  let interviewFiles = [];

  function matUid(id) { return 'mat|' + school.name + '|' + id; }

  // 每条材料对应「要求依据」：哪些通知里明确要求了它
  function reqsFor(specId) {
    const hits = [];
    REQ.forEach(function (r) {
      const matched = (r.items || []).filter(function (it) {
        const types = (it && it.types) || [];
        return types.indexOf(specId) >= 0;
      });
      if (matched.length) hits.push({ rec: r, items: matched });
    });
    return hits;
  }

  function renderTplStatus() {
    const el = document.getElementById('tplStatus');
    if (!el) return;
    const st = ((window.TEMPLATE_STATUS || {}).schools || {})[school.name];
    if (!st) { el.innerHTML = ''; return; }
    const map = {
      '已同步': 'badge-ok', '部分需验证码': 'badge-warn', '需验证码': 'badge-warn',
      '有附件但下载失败': 'badge-warn', '通知页无附件': '', '无近两年通知': ''
    };
    const key = st.state.split('（')[0];
    const tplN = (SMAT.templates || []).length;
    const remN = (SMAT.remote || []).length;
    el.innerHTML = '<span class="badge ' + (map[key] || '') + '" title="模板同步状态（全量审计 2026-11-03）">模板：' + A.esc(st.state) + '</span>' +
      '<span class="small muted"> 附件 ' + (st.local || 0) + ' · 可当模板 ' + tplN + (remN ? ' · 远程 ' + remN : '') + '</span>';
  }

  function renderReqChips() {
    const box = document.getElementById('reqChips');
    if (!box) return;
    if (!REQ.length) {
      box.innerHTML = '<span class="muted small">暂未抽到要求原文，可点上方「官方入口」看通知</span>';
      return;
    }
    box.innerHTML = REQ.slice(0, 4).map(function (r) {
      return '<a class="chip" style="text-decoration:none" title="' + A.esc(r.title) + '" href="' + A.esc(r.url) + '" target="_blank">' +
        A.esc(r.year || '') + ' · ' + A.esc((r.stage || '要求')) + ' · ' + (r.items || []).length + ' 项 ↗</a>';
    }).join('');
  }

  function renderReqDetail() {
    const box = document.getElementById('reqBox');
    if (!box) return;
    if (!REQ.length) {
      box.innerHTML = '<p class="muted small">这所学校的通知正文暂时没抽到材料要求（可能是 PDF/图片附件）。点上面「官方入口 → 推免/通知公告」看原文，或按表格里的通用项准备。</p>';
      return;
    }
    box.innerHTML = REQ.map(function (r) {
      return '<div style="padding:10px 0;border-bottom:1px dashed var(--line)">' +
        '<div class="small" style="font-weight:600">' + A.esc(r.year || '') + ' · ' + A.esc(r.title) + '</div>' +
        '<ol class="small" style="margin:6px 0 0;padding-left:20px">' +
        (r.items || []).map(function (it) { return '<li>' + A.esc(it.text || it) + '</li>'; }).join('') + '</ol>' +
        '<a class="small" href="' + A.esc(r.url) + '" target="_blank" rel="noopener">看原文 ↗</a></div>';
    }).join('');
  }

  function findTemplate(id) {
    return (SMAT.templates || []).find(function (t) { return t.type === id; });
  }
  function findRemote(id) {
    return (SMAT.remote || []).filter(function (t) { return t.type === id; });
  }

  function filesFor(spec) {
    const prefix = spec.id + '_';
    return submitFiles.filter(function (f) {
      if (f.name.indexOf(prefix) === 0) return true;
      if (!spec.keywords || !spec.keywords.length) return false;
      return spec.keywords.some(function (k) { return f.name.indexOf(k) >= 0; });
    });
  }

  function renderMatTable() {
    const tbl = document.getElementById('matTable');
    if (!tbl) return;
    const head = '<thead><tr><th style="min-width:150px">材料</th><th>适用阶段</th><th style="min-width:120px">要求依据</th><th style="min-width:190px">校方模板</th><th style="min-width:150px">我的文件</th><th style="width:64px">状态</th></tr></thead>';
    const body = MSPEC.map(function (spec) {
      const tpl = findTemplate(spec.id);
      const remote = findRemote(spec.id);
      const mine = filesFor(spec);
      const done = A.isChecked(matUid(spec.id));
      const reqs = reqsFor(spec.id);

      const reqCell = reqs.length
        ? reqs.slice(0, 2).map(function (x) {
          return '<a class="chip" style="text-decoration:none" title="' + A.esc(x.items.map(function (i) { return i.text; }).join(' / ')) +
            '" href="' + A.esc(x.rec.url) + '" target="_blank">' + A.esc(x.rec.year) + ' · ' + A.esc(x.rec.stage || '') + '</a>';
        }).join('') + (reqs.length > 2 ? '<span class="small muted"> +' + (reqs.length - 2) + '</span>' : '')
        : '<span class="muted small">通用项</span>';

      let tplCell = '';
      if (tpl) {
        tplCell += tpl.path
          ? '<a class="small" href="' + encodeURI(tpl.path) + '" target="_blank">📄 ' + A.esc(tpl.name) + '</a>'
          : '<span class="small muted">📄 ' + A.esc(tpl.name) + '（仅本地版可打开）</span>';
      }
      if (remote.length) {
        tplCell += (tpl ? '<div class="mt-8"></div>' : '') + remote.map(function (r) {
          return '<div class="mt-8"><a class="small" href="' + A.esc(r.url) + '" target="_blank" rel="noopener" title="' + A.esc(r.sourceTitle || '') + '">🔗 ' +
            A.esc(r.displayName || r.name || '官网下载') + '</a> ' +
            '<span class="badge badge-warn">' + A.esc(r.reason || '官网下载') + '</span>' +
            (r.sourceUrl ? ' <a class="small muted" href="' + A.esc(r.sourceUrl) + '" target="_blank" rel="noopener">通知页 ↗</a>' : '') +
            '</div>';
        }).join('');
        tplCell += '<div class="small muted mt-8">官网附件有验证码防盗链，点开后输验证码即可下载（无法代下）</div>';
      }
      if (!tplCell) tplCell = '<span class="muted small">该校未提供</span>';

      const mineCell = mine.length
        ? mine.map(function (f) { return '<div class="small">✅ ' + A.esc(f.name.replace(spec.id + '_', '')) + '</div>'; }).join('')
        : '<span class="muted small">未上传</span>';

      return '<tr data-mat="' + A.esc(spec.id) + '">' +
        '<td><b>' + A.esc(spec.name) + '</b>' + (spec.core ? ' <span class="badge badge-warn">必备</span>' : '') +
        '<div class="small muted">' + A.esc(spec.hint || '') + '</div></td>' +
        '<td class="small">' + A.esc(spec.stage) + '</td>' +
        '<td class="small">' + reqCell + '</td>' +
        '<td class="small">' + tplCell + '</td>' +
        '<td class="small">' + mineCell +
        '<button class="btn btn-sm mt-8" data-up="' + A.esc(spec.id) + '">上传</button></td>' +
        '<td><input type="checkbox" data-chk="' + A.esc(spec.id) + '" ' + (done ? 'checked' : '') + ' style="width:16px;height:16px;accent-color:#2f6f8f"></td>' +
        '</tr>';
    }).join('');
    tbl.innerHTML = head + '<tbody>' + body + '</tbody>';

    tbl.querySelectorAll('[data-up]').forEach(function (btn) {
      btn.addEventListener('click', function () { pickUpload(btn.getAttribute('data-up')); });
    });
    tbl.querySelectorAll('[data-chk]').forEach(function (chk) {
      chk.addEventListener('change', function () {
        A.toggleCheck(matUid(chk.getAttribute('data-chk')));
        updateMatProgress();
      });
    });
    updateMatProgress();
  }
  function updateMatProgress() {
    const core = MSPEC.filter(function (s) { return s.core; });
    const doneCore = core.filter(function (s) { return filesFor(s).length || A.isChecked(matUid(s.id)); }).length;
    const allDone = MSPEC.filter(function (s) { return filesFor(s).length || A.isChecked(matUid(s.id)); }).length;
    const el = document.getElementById('matProgress');
    if (el) el.textContent = '必备 ' + doneCore + '/' + core.length + ' · 全部 ' + allDone + '/' + MSPEC.length;
  }

  function pickUpload(specId) {
    if (!A.Bridge.available) {
      alert('上传需要本地服务：双击 启动网站.bat，从 http://127.0.0.1:8787 打开本站。\n\n也可以点「打开文件夹」手动放进去。');
      return;
    }
    const input = document.createElement('input');
    input.type = 'file'; input.multiple = true;
    input.onchange = function () { uploadFiles(Array.from(input.files), specId); };
    input.click();
  }

  async function uploadFiles(list, specId) {
    if (!list.length) return;
    const dir = wsPath('02_提交材料');
    let ok = 0;
    for (const f of list) {
      const named = new File([f], (specId ? specId + '_' : '') + f.name, { type: f.type });
      if (await A.Bridge.upload(dir, named)) ok++;
    }
    await refreshFiles();
    if (ok < list.length) alert('部分文件上传失败 ' + ok + '/' + list.length);
  }

  function openFolder(p) {
    if (!A.Bridge.available) {
      alert('需要本地服务才能直接打开文件夹。\n\n请双击「启动网站.bat」，用 http://127.0.0.1:8787 打开本站后再点。\n\n文件夹路径：\n06_保研网站\\' + p);
      return;
    }
    A.Bridge.openFolder(p).then(function (ok) { if (!ok) alert('打开失败：' + p); });
  }

  async function refreshFiles() {
    if (!A.Bridge.available) {
      submitFiles = []; interviewFiles = [];
      renderMatTable();
      const hint = document.getElementById('dropHint');
      if (hint) hint.textContent = '静态模式：双击 启动网站.bat 后可上传';
      const intList = document.getElementById('filesInterview');
      if (intList) intList.innerHTML = '<li class="muted small">（静态模式不显示）</li>';
      return;
    }
    submitFiles = await A.Bridge.list(wsPath('02_提交材料'));
    interviewFiles = await A.Bridge.list(wsPath('03_面试与复试'));
    const intList = document.getElementById('filesInterview');
    if (intList) {
      intList.innerHTML = interviewFiles.length
        ? interviewFiles.map(function (f) { return '<li class="small">' + A.esc(f.name) + '</li>'; }).join('')
        : '<li class="muted small">（暂无）</li>';
    }
    renderMatTable();
  }

  function bindMaterialsCenter() {
    const wsEl = document.getElementById('wsPath');
    if (wsEl) wsEl.textContent = '06_保研网站\\' + wsPath();
    const drop = document.getElementById('drop');
    const hint = document.getElementById('dropHint');
    if (hint) hint.textContent = '已连接本地服务';

    document.getElementById('btnOpen').addEventListener('click', function () { openFolder(wsPath()); });
    document.getElementById('btnOpenInterview').addEventListener('click', function () { openFolder(wsPath('03_面试与复试')); });
    document.getElementById('btnCopy').addEventListener('click', function () {
      const p = 'D:\\claude\\6_保研\\06_保研网站\\' + wsPath();
      if (navigator.clipboard) navigator.clipboard.writeText(p);
      this.textContent = '已复制'; const self = this;
      setTimeout(function () { self.textContent = '复制路径'; }, 1200);
    });
    document.getElementById('btnRefresh').addEventListener('click', refreshFiles);

    if (drop) {
      drop.addEventListener('click', function () { pickUpload(''); });
      ['dragenter', 'dragover'].forEach(function (ev) { drop.addEventListener(ev, function (e) { e.preventDefault(); drop.classList.add('over'); }); });
      ['dragleave', 'drop'].forEach(function (ev) { drop.addEventListener(ev, function (e) { e.preventDefault(); drop.classList.remove('over'); }); });
      drop.addEventListener('drop', function (e) {
        if (!A.Bridge.available) { alert('上传需要本地服务，见提示。'); return; }
        uploadFiles(Array.from(e.dataTransfer.files || []), '');
      });
    }

    document.addEventListener('bridge-ready', function (e) {
      if (hint) hint.textContent = e.detail.available ? '已连接本地服务' : '静态模式：双击 启动网站.bat 后可上传';
      if (e.detail.available) refreshFiles();
    });

    renderReqChips(); renderReqDetail(); renderTplStatus();
    renderMatTable();
    refreshFiles();
  }

  function bindNotes() {
    const key = 'note.' + school.name;
    const ta = document.getElementById('notes');
    ta.value = A.getStore(key, '');
    document.getElementById('btnSaveNote').addEventListener('click', function () {
      A.setStore(key, ta.value);
      document.getElementById('noteStatus').textContent = '已保存 ' + new Date().toLocaleTimeString();
    });
  }

  function renderNearby() {
    const list = window.SCHOOLS.filter(function (s) { return s.region === school.region && s.name !== school.name; })
      .sort(function (a, b) { return (Number(b.inA45) - Number(a.inA45)) || a.province.localeCompare(b.province, 'zh'); })
      .slice(0, 8);
    document.getElementById('nearby').innerHTML = list.map(function (s) {
      return '<a class="card hover school-card" href="school.html?name=' + encodeURIComponent(s.name) + '" style="color:inherit">' +
        '<div class="name" style="font-size:15px">' + A.esc(s.name) + '</div>' +
        '<div class="meta">' + A.esc(s.province) + ' · ' + A.esc(s.city) + '</div>' +
        '<div class="badges">' + A.flagBadges(s) + '</div></a>';
    }).join('');
  }

  // ================= 院系通知（夏令营 / 推免 / 复试 / 拟录取） =================
  const DEPT_STAGES = ['冬令营', '春令营', '夏令营', '推免办法', '预报名', '复试', '拟录取公示', '其他'];
  let deptStage = '';

  function deptItems() {
    const curated = ((window.DEPT_CAMPS || {})[school.name] || []).map(function (c) {
      return Object.assign({ stage: c.stage || '夏令营', verified: true }, c);
    });
    const auto = (window.DEPT_NOTICES || []).filter(function (n) { return n.school === school.name; })
      .map(function (n) { return Object.assign({ verified: false }, n); });
    const all = curated.concat(auto);
    // 去重（同 URL 优先保留人工核验的）
    const seen = {};
    all.forEach(function (x) {
      const k = x.url;
      if (!seen[k] || (x.verified && !seen[k].verified)) seen[k] = x;
    });
    return Object.keys(seen).map(function (k) { return seen[k]; });
  }

  function renderDeptNotices() {
    const box = document.getElementById('deptCamps');
    const tabs = document.getElementById('deptStageTabs');
    if (!box) return;
    const DLINKS = (window.DEPT_LINKS || {})[school.name] || [];
    const all = deptItems();

    if (!all.length && !DLINKS.length) {
      if (tabs) tabs.innerHTML = '';
      box.innerHTML = '<div class="card"><p class="muted small">还没有收录这所学校的院系通知。' +
        '学院自己发的推免/复试/拟录取通知可以从「官方入口 → 推免/通知公告」或 <a href="camps.html">院系通知汇总页</a> 找。' +
        '找到后可放进 <span class="mono">data/department-camps.js</span>（人工核验）或等自动抽取覆盖。</p></div>';
      return;
    }

    const fieldBadge = function (f) {
      if (f === '教育技术学') return '<span class="badge badge-edu">教育技术学</span>';
      if (f === '计算机') return '<span class="badge badge-cs">计算机</span>';
      return '';
    };
    const stageBadge = function (s) {
      const map = { '夏令营': 'badge-cs', '推免办法': 'badge-a', '预报名': 'badge-ok', '复试': 'badge-warn', '拟录取公示': 'badge-syl', '其他': '' };
      return '<span class="badge ' + (map[s] || '') + '">' + A.esc(s) + '</span>';
    };

    // 阶段筛选条
    const present = DEPT_STAGES.filter(function (s) { return all.some(function (x) { return x.stage === s; }); });
    if (tabs) {
      tabs.innerHTML = ['<span class="chip' + (deptStage === '' ? ' on' : '') + '" data-dstage="">全部 ' + all.length + '</span>']
        .concat(present.map(function (s) {
          const n = all.filter(function (x) { return x.stage === s; }).length;
          return '<span class="chip' + (deptStage === s ? ' on' : '') + '" data-dstage="' + s + '">' + s + ' ' + n + '</span>';
        })).join('');
      tabs.querySelectorAll('[data-dstage]').forEach(function (el) {
        el.addEventListener('click', function () { deptStage = el.getAttribute('data-dstage'); renderDeptNotices(); });
      });
    }

    const list = deptStage ? all.filter(function (x) { return x.stage === deptStage; }) : all;
    const byYear = {};
    list.forEach(function (c) { (byYear[c.year] = byYear[c.year] || []).push(c); });
    const years = Object.keys(byYear).filter(function (y) { return y && y !== 'null'; })
      .sort(function (a, b) { return Number(b) - Number(a); });

    let html = '';
    years.forEach(function (y, i) {
      const items = byYear[y];
      const byStage = {};
      items.forEach(function (c) { (byStage[c.stage] = byStage[c.stage] || []).push(c); });
      const body = DEPT_STAGES.filter(function (s) { return byStage[s]; }).map(function (s) {
        const rows = byStage[s].sort(function (a, b) {
          return (a.field === b.field ? 0 : a.field === '教育技术学' ? -1 : 1) || (a.college || '').localeCompare(b.college || '', 'zh');
        }).map(function (c) {
          return '<div class="stage-item"><div class="row">' +
            '<span><a href="' + A.esc(c.url) + '" target="_blank" rel="noopener">' + A.esc(c.title) + ' ↗</a></span>' +
            '<span class="date">' + A.esc(c.published || '') + '</span></div>' +
            '<div class="chip-group mt-8">' + fieldBadge(c.field) +
            '<span class="chip" style="cursor:default">' + A.esc(c.college || '院系') + '</span>' +
            (c.verified ? '<span class="badge badge-ok">已核验</span>' : '<span class="badge">自动抽取</span>') +
            '</div>' +
            (c.note ? '<div class="small muted mt-8">' + A.esc(c.note) + '</div>' : '') +
            '</div>';
        }).join('');
        return '<div class="stage-group"><div class="stage-head">' + A.esc(s) + ' <span class="n">' + byStage[s].length + ' 条</span></div>' + rows + '</div>';
      }).join('');
      html += '<details class="year-block' + (i === 0 ? ' latest' : '') + '"' + (i === 0 ? ' open' : '') + '>' +
        '<summary>' + y + ' 年 <span class="small muted" style="font-weight:400">' + items.length + ' 条院系通知</span></summary>' +
        '<div class="year-body">' + body + '</div></details>';
    });

    if (!html) html = '<div class="card"><p class="muted small">该阶段暂无院系通知。</p></div>';

    if (DLINKS.length) {
      html += '<div class="card mt-16"><h3>学院栏目入口</h3><p class="hint">今年没发的，明年大概率还是这些页面发布。</p>' +
        DLINKS.map(function (l) {
          return '<div class="flex" style="justify-content:space-between;gap:12px;padding:8px 0;border-bottom:1px dashed var(--line)">' +
            '<span>' + A.esc(l.college) + ' ' + fieldBadge(l.field) + '</span>' +
            '<a class="mono small" href="' + A.esc(l.url) + '" target="_blank" rel="noopener">打开 ↗</a></div>';
        }).join('') + '</div>';
    }
    box.innerHTML = html;
  }
  document.addEventListener('DOMContentLoaded', function () {
    renderHead(); renderSysBox(); renderLinks(); renderDocs(); renderDeptNotices();
    bindMaterialsCenter(); bindNotes(); renderNearby();
  });
})();
