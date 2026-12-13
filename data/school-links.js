// 45 所 A 类高校的研招官网 / 推免 / 夏令营入口
// 来源：逐站 web_fetch 打开确认（2026-11-03）。status=已确认 表示页面可打开且标题与研究生招生相关；
// 未确认 表示本环境被反爬拦截或 JS 渲染，域名可信但请人工复核。
window.SCHOOL_LINKS = {
  '清华大学': { url: 'https://yz.tsinghua.edu.cn/', notice: 'https://yz.tsinghua.edu.cn/zsxx/sszs/tjms.htm', status: '已确认', note: '推免专栏在「硕士招生-推荐免试」tjms.htm；zxgg.htm 是全校最新公告（多为博士/专业目录），不是推免专栏。夏令营由各院系自行发布。' },
  '北京大学': { url: 'https://admission.pku.edu.cn/', notice: 'https://admission.pku.edu.cn/tzgg/index.htm', xly: 'https://admission.pku.edu.cn/xly/index.htm', status: '已确认', note: '通知公告里推免办法多为直链 PDF；夏令营有独立栏目（共 2 页，翻页 index1.htm）' },
  '中国人民大学': { url: 'https://pgs.ruc.edu.cn/', notice: 'https://pgs.ruc.edu.cn/sszs/tjms.htm', status: '已确认', note: '推免栏目更新较慢（共 12 条跨多年），分页 tjms/2.htm、tjms/3.htm；夏令营只有各学院发布' },
  '北京航空航天大学': { url: 'https://yzb.buaa.edu.cn/', notice: 'https://yzb.buaa.edu.cn/zxsd/dtxx.htm', status: '已确认', note: '研招 yzb.buaa.edu.cn 与研究生院 graduate.buaa.edu.cn 不同' },
  '北京理工大学': { url: 'https://grd.bit.edu.cn/', notice: 'https://grd.bit.edu.cn/zsgz/ssyjs/gzzd_ss/index.htm', status: '已确认', note: '推免办法只在「硕士招生-招生简章」栏目（不是通知公告）；校级无夏令营栏目，看各学院（如教育学院 se.bit.edu.cn）' },
  '中国农业大学': { url: 'https://yz.cau.edu.cn/', notice: 'https://yz.cau.edu.cn/col/col41740/index.html', status: '已确认' },
  '北京师范大学': { url: 'https://yz.bnu.edu.cn/', notice: 'https://yz.bnu.edu.cn/list/master_board', status: '已确认', note: '夏令营无独立栏目，但有一页汇总：https://yz.bnu.edu.cn/detail/7c284e1f-7162-4350-91c5-359174696f79 （按院系列出，持续更新）' },
  '中央民族大学': { url: 'https://grs.muc.edu.cn/yjsyzsw/', notice: 'https://grs.muc.edu.cn/yjsyzsw/sszs/tjms.htm', status: '已确认' },
  '南开大学': { url: 'https://yzb.nankai.edu.cn/', notice: 'https://yzb.nankai.edu.cn/2583/list.htm', xly: 'https://yzb.nankai.edu.cn/2584/list.htm', status: '已确认' },
  '天津大学': { url: 'https://yzb.tju.edu.cn/', notice: 'https://yzb.tju.edu.cn/xwzx/zxxx/', status: '已确认', note: '全站 GBK 编码，浏览器正常，脚本抓取会乱码' },
  '大连理工大学': { url: 'https://gs.dlut.edu.cn/yjszs.htm', notice: 'https://gs.dlut.edu.cn/yjszs/sss/tjms.htm', status: '已确认' },
  '东北大学': { url: 'http://yz.neu.edu.cn/', notice: 'http://yz.neu.edu.cn/5932/list.htm', status: '已确认' },
  '吉林大学': { url: 'https://yzb.jlu.edu.cn/', notice: 'https://yzb.jlu.edu.cn/index/tzgg.htm', status: '已确认' },
  '哈尔滨工业大学': { url: 'https://yzb.hit.edu.cn/', notice: 'https://yzb.hit.edu.cn/ssgg_22276/list.htm', status: '已确认' },
  '复旦大学': { url: 'https://gsao.fudan.edu.cn/', notice: 'https://gsao.fudan.edu.cn/15003/list.htm', status: '已确认' },
  '同济大学': { url: 'https://yz.tongji.edu.cn/', notice: 'https://yz.tongji.edu.cn/zsxw/ggtz.htm', status: '已确认' },
  '上海交通大学': { url: 'https://yzb.sjtu.edu.cn/', notice: 'https://yzb.sjtu.edu.cn/zkxx/sszs', status: '已确认' },
  '华东师范大学': { url: 'https://yjszs.ecnu.edu.cn/', notice: 'https://yjszs.ecnu.edu.cn/43264/list.htm', xly: 'https://yjszs.ecnu.edu.cn/43272/list.htm', status: '已确认' },
  '南京大学': { url: 'https://yzb.nju.edu.cn/', notice: 'https://yzb.nju.edu.cn/xlyxx/list.htm', status: '已确认' },
  '东南大学': { url: 'https://yzb.seu.edu.cn/', notice: 'https://yzb.seu.edu.cn/6676/list.htm', status: '已确认' },
  '浙江大学': { url: 'http://www.grs.zju.edu.cn/yjszs/', notice: 'http://www.grs.zju.edu.cn/yjszs/28498/list.htm', xly: 'http://www.grs.zju.edu.cn/yjszs/28474/list.htm', status: '已确认', note: '旧链接 grs.zju.edu.cn/redir.php 已失效，用 www.grs.zju.edu.cn/yjszs/' },
  '中国科学技术大学': { url: 'https://yz.ustc.edu.cn/', notice: 'https://yz.ustc.edu.cn/column/182', status: '已确认' },
  '厦门大学': { url: 'https://zs.xmu.edu.cn/sss.htm', notice: 'https://zs.xmu.edu.cn/sss.htm', status: '已确认', note: '厦大无独立研招域名，研究生入口是 zs.xmu.edu.cn 的 /sss.htm（硕士）、/bss.htm（博士），勿用 /bks.htm（本科）' },
  '山东大学': { url: 'https://yz.sdu.edu.cn/', notice: 'https://yz.sdu.edu.cn/index/tzgg.htm', status: '已确认' },
  '中国海洋大学': { url: 'https://yz.ouc.edu.cn/', notice: 'https://yz.ouc.edu.cn/tzgg/list.htm', status: '已确认' },
  '武汉大学': { url: 'https://wdyz.whu.edu.cn/', notice: 'https://wdyz.whu.edu.cn/sszs/tms.htm', xly: 'https://wdyz.whu.edu.cn/sszs/xly.htm', status: '已确认', note: '研招是 wdyz.whu.edu.cn；yzb.whu.edu.cn 不存在（DNS 失败）' },
  '华中科技大学': { url: 'http://gszs.hust.edu.cn/', notice: 'http://gszs.hust.edu.cn/zsxx/ggtz.htm', status: '已确认' },
  '中南大学': { url: 'https://yz.csu.edu.cn/', notice: 'https://yz.csu.edu.cn/sszs/tzgg.htm', xly: 'https://yz.csu.edu.cn/xly.htm', status: '已确认' },
  '湖南大学': { url: 'https://gra.hnu.edu.cn/', notice: 'https://gra.hnu.edu.cn/zsxx/sszs.htm', status: '已确认' },
  '国防科技大学': { url: 'https://yjszs.nudt.edu.cn/index/index.view?keyId=1', notice: 'https://yjszs.nudt.edu.cn/pubweb/homePageList/generalCollectionPage.view?keyId=2', status: '已确认', note: '根路径是纯 JS 壳，须用带 keyId 的地址。「硕士招生」keyId=16 是 AJAX 分页、静态抓不到，通知公告 keyId=2 可以。' },
  '华中师范大学': { url: 'https://gs.ccnu.edu.cn/', notice: 'https://gs.ccnu.edu.cn/zsgz/ssyjs.htm', status: '已确认', note: '**不在湖南选调 A 类 45 所内**（属 147 所 B 类，本科起可报市州直）。无独立推免栏目，推免与统考混在「招生工作-硕士研究生」里；夏令营各学院自行发布。' },
  '中山大学': { url: 'https://graduate.sysu.edu.cn/', notice: 'https://graduate.sysu.edu.cn/zsw/postgraduate', status: '已确认' },
  '华南理工大学': { url: 'https://yz.scut.edu.cn/', notice: 'https://yz.scut.edu.cn/sszs/list.htm', status: '已确认' },
  '四川大学': { url: 'https://yz.scu.edu.cn/', notice: 'https://yz.scu.edu.cn/zsxx/newslist/ss/gg', status: '已确认' },
  '电子科技大学': { url: 'https://yz.uestc.edu.cn/', notice: 'https://yz.uestc.edu.cn/sszs/tzgg.htm', xly: 'https://yz.uestc.edu.cn/zsxc1/xly.htm', status: '已确认' },
  '重庆大学': { url: 'https://yz.cqu.edu.cn/', notice: 'https://yz.cqu.edu.cn/ss_news.html', status: '已确认', note: '站点标题仍标「测试版」，但内容是正式通知' },
  '西安交通大学': { url: 'https://yz.xjtu.edu.cn/', notice: 'https://yz.xjtu.edu.cn/index/tzgg.htm', tms: 'https://yz.xjtu.edu.cn/index/tms.htm', status: '已确认' },
  '西北工业大学': { url: 'https://yzb.nwpu.edu.cn/', notice: 'https://yzb.nwpu.edu.cn/new/sszs/zsgg.htm', status: '已确认' },
  '西北农林科技大学': { url: 'https://yz.nwsuaf.edu.cn/', notice: 'https://yz.nwsuaf.edu.cn/tzgg/index.htm', status: '已确认' },
  '兰州大学': { url: 'https://yz.lzu.edu.cn/', notice: '', status: '未确认', note: '站点有 WAF 反爬（HTTP 412），域名可信，需人工浏览器打开复核' },
  '中国科学院大学': { url: 'https://admission.ucas.ac.cn/', notice: 'https://admission.ucas.ac.cn/ShowArticle/newslist/4c7e0e9f-2311-47a0-8f12-b0ec992078ac', status: '已确认' },
  '中国社会科学院大学': { url: 'https://skdzs.ucass.edu.cn/', notice: 'https://skdzs.ucass.edu.cn/sszs1/zsxx.htm', status: '已确认', note: 'yz.ucass.edu.cn 只是报名登录平台，通知在 skdzs.ucass.edu.cn' },
  '中国政法大学': { url: 'https://yjsy.cupl.edu.cn/', notice: '', status: '未确认', note: '正文 JS 渲染，列表页 URL 未能验证；推免直博通知形如 /info/1026/xxxxx.htm' },
  '中央财经大学': { url: 'https://gs.cufe.edu.cn/', notice: 'https://gs.cufe.edu.cn/zsgz/sszs_sz_.htm', status: '已确认', note: 'yz.cufe.edu.cn 不存在，用 gs.cufe.edu.cn' },
  '湖南师范大学': {
    url: 'https://yjsy.hunnu.edu.cn/', notice: 'https://yjsy.hunnu.edu.cn/zsks/sszk1.htm', status: '已确认',
    xly: '', tms: 'https://yjsy.hunnu.edu.cn/info/1027/16309.htm',
    predoc: 'http://yjsyzsxt.hunnu.edu.cn/zsxt2026/tmsgl/default.aspx',
    catalog: 'https://yjsy.hunnu.edu.cn/info/1027/15955.htm',
    note: '本校：2027 推免章程 https://yjsy.hunnu.edu.cn/info/1027/16309.htm ；专业目录与考试科目 https://yjsy.hunnu.edu.cn/info/1027/15955.htm'
  },
  '湘潭大学': { url: 'https://yjsc.xtu.edu.cn/', notice: 'https://yjsc.xtu.edu.cn/zsgl/sszs.htm', status: '已确认', note: 'yjszs.xtu.edu.cn 返回 403（疑似废弃），用 yjsc.xtu.edu.cn' },
};

// 合并进 SCHOOLS
(function () {
  if (!window.SCHOOLS || !window.SCHOOL_LINKS) return;
  window.SCHOOLS.forEach(function (s) {
    const l = window.SCHOOL_LINKS[s.name];
    if (!l) return;
    s.url = l.url || '';
    s.notice = l.notice || '';
    s.xly = l.xly || '';
    s.tms = l.tms || '';
    s.linkStatus = l.status;
    s.linkNote = l.note || '';
  });
})();
