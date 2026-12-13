// 站点与个人配置（可直接改这里）
window.CONFIG = {
  updated: '2026-11-03',
  siteName: '保研工作台',
  owner: {},
    cycle: {
    label: '2028 级研究生（2027 年保研）',
    campYear: 2027,
    xlyMonths: '2027 年 5—7 月',
    ytmMonths: '2027 年 8—9 月',
    systemOpen: '2027-09-28',
    note: '2027 年保研季的关键日期以教育部推免服务系统与各校研究生院公告为准。',
  },
  // 本地院校工作区根目录（相对于本网站目录）
  workspace: {
    root: '院校',
    subdirs: ['01_官方文件', '02_提交材料', '03_面试与复试'],
  },
  // 重点关注院校（首页展示，按你的意向顺序）
  focusSchools: [
    '清华大学', '北京大学', '中国人民大学', '北京航空航天大学', '北京理工大学',
    '中国农业大学', '北京师范大学', '中央民族大学',
    '国防科技大学', '中南大学', '湖南大学',
    '华东师范大学', '华中师范大学',
  ],
  // 意向院校梯队（决定院校库默认排序与首页展示顺序）
  // 可随时改：把学校名加进对应梯队的 schools 数组即可
  schoolPriority: [
    {
      tier: 1, label: '北京 985', hint: '你明确的首选地域 + 层次',
      schools: ['清华大学', '北京大学', '中国人民大学', '北京航空航天大学', '北京理工大学',
        '中国农业大学', '北京师范大学', '中央民族大学'],
    },
    {
      tier: 2, label: '湖南 985', hint: '本省，复试方便，且都在选调 A 类',
      schools: ['国防科技大学', '中南大学', '湖南大学'],
    },
    {
      tier: 3, label: '教育技术学强校（指定）', hint: '你点名的两所；注意华中师大不在选调 A 类 45 所内',
      schools: ['华东师范大学', '华中师范大学'],
    },
    {
      tier: 4, label: '其他 A 类（45 所）', hint: '其余可报省直的 985，按层次与专业匹配度排',
      schools: [],
    },
    {
      tier: 5, label: '其他 B 类（147 所）', hint: '本科起可报市州直，教育技术学强校多在此列',
      schools: [],
    },
  ],
  // 系统入口
  systems: [
    {
      group: '国家系统', items: [
        { name: '推免服务系统（国家）', url: 'https://yz.chsi.com.cn/tm', desc: '9 月下旬开放，填志愿、接收复试/待录取通知，必须在此确认才算录取' },
        { name: '研招网', url: 'https://yz.chsi.com.cn/', desc: '专业目录、招生简章、院校库查询' },
        { name: '学信网（学籍验证）', url: 'https://www.chsi.com.cn/', desc: '下载《教育部学籍在线验证报告》，选调与推免都要用' },
      ]
    },
    {
      group: '湖南省选调', items: [
        { name: '湖南人事考试网（选调报名）', url: 'https://rst.hunan.gov.cn/rst/hnrsksw/rskswsy.html', desc: '定向/常规选调网上报名、准考证、成绩查询' },
        { name: '红星网（公告发布）', url: 'https://www.hxw.gov.cn/', desc: '省委组织部官网，选调公告与附件在此发布' },
      ]
    },
    {
      group: '本校与目标校', items: [
        { name: '湖南师范大学研究生院', url: 'https://yjsy.hunnu.edu.cn/', desc: '本校推免章程、专业目录、各学院联系方式' },
        { name: '湖南师范大学推免预报名系统', url: 'http://yjsyzsxt.hunnu.edu.cn/zsxt2026/tmsgl/default.aspx', desc: '本校接收推免生预报名（每年 9 月开放，链接年度可能变化）' },
      ]
    },
  ],
};
