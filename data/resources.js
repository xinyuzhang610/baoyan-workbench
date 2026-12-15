// 推荐学习资源（GitHub 高星项目 + 常用信息渠道）
// 星数为 2026-12-15 通过 GitHub API 实测
window.RESOURCES = {
  updated: '2026-12-15',
  groups: [
    {
      id: 'mine',
      name: '我做的项目',
      desc: '自己的几个项目互相串一下：学习笔记 → 数模展示页 → 本站源码。',
      items: [
        { name: '学习笔记 · 手写风项目复盘', url: 'https://xinyuzhang610.github.io/learning-notes/', stars: null,
          desc: '从每个项目里「学到了什么 / 踩了什么坑 / 下一步」——手写风笔记（仓库 learning-notes）' },
        { name: 'CSP 认证备考', url: 'https://xinyuzhang610.github.io/csp-prep/', stars: null,
          desc: 'CCF CSP 认证：官方赛制、五题策略、知识地图、刷题计划、资料与 4 小时模考计时（仓库 csp-prep）' },
        { name: '数模 MathorCup 2026 · 展示页', url: 'https://xinyuzhang610.github.io/mathorcup-2026/', stars: null,
          desc: '2026 MathorCup 赛道 A 参赛代码与结果展示（仓库 mathorcup-2026）' },
        { name: '保研工作台 · 本站源码', url: 'https://github.com/xinyuzhang610/baoyan-workbench', stars: null,
          desc: '本站公开脱敏版：数据 + 页面 + 每日自动更新' },
      ],
    },
    {
      id: 'baoyan',
      name: '保研文书与信息',
      desc: '简历、文书模板与信息渠道——保研材料的第一手参考。',
      items: [
        { name: 'yuezih/King-of-Pigeon', url: 'https://github.com/yuezih/King-of-Pigeon', stars: 2300, lang: 'TeX',
          desc: '计算机保研简历与文书实用模板（简历 / 个人陈述 / 推荐信）' },
        { name: '保研论坛 · 冬令营通知版块', url: 'https://www.eeban.com/forum.php?mod=forumdisplay&fid=611&filter=typeid&typeid=3017', stars: null,
          desc: '冬令营 / 夏令营 / 预推免通知的民间汇总，更新最快（论坛里也有广告，注意分辨）' },
        { name: '北京师范大学人工智能学院 · 通知公告', url: 'https://ai.bnu.edu.cn/ggjxz/tzgg/index.htm', stars: null,
          desc: 'A 方向（计算机科学与技术 / 计算机技术 / 人工智能 / 智能科学与技术）的夏令营与推免考核通知' },
      ],
    },
    {
      id: 'algo',
      name: '算法与机试（计算机方向）',
      desc: '上机测试考「程序设计 + 数据结构与算法」；这三个仓库是公认最好用的中文刷题资料。',
      items: [
        { name: 'krahets/hello-algo', url: 'https://github.com/krahets/hello-algo', stars: 133263, lang: 'Java',
          desc: '《Hello 算法》：动画图解、一键运行的数据结构与算法教程，多种语言代码' },
        { name: 'labuladong/fucking-algorithm', url: 'https://github.com/labuladong/fucking-algorithm', stars: 136146, lang: 'Markdown',
          desc: 'LeetCode 算法套路与框架总结（刷题「怎么想」）' },
        { name: 'CyC2018/CS-Notes', url: 'https://github.com/CyC2018/CS-Notes', stars: 186694, lang: 'Markdown',
          desc: '技术面试必备基础知识 + LeetCode 题解，覆盖操作系统 / 网络 / 数据库 / 系统设计' },
        { name: 'CCF CSP 认证官网', url: 'https://cspro.org', stars: null,
          desc: '报名 / 成绩查询 / 往期真题；5 题 500 分、4 小时上机，部分学院作为推免加分参考' },
      ],
    },
    {
      id: 'paper',
      name: '科研绘图与论文写作',
      desc: '顶刊风格的图表、论文润色与 PDF 处理——做汇报、写论文直接用。',
      items: [
        { name: 'garrettj403/SciencePlots', url: 'https://github.com/garrettj403/SciencePlots', stars: 9477, lang: 'Python',
          desc: 'matplotlib 期刊风格（nature / science / ieee / cell），本项目数模图表用的就是它' },
        { name: 'Yuan1z0825/nature-skills', url: 'https://github.com/Yuan1z0825/nature-skills', stars: 57221, lang: 'Markdown',
          desc: '符合 Nature 论文学术表达和科研绘图的 Skills' },
        { name: 'binary-husky/gpt_academic', url: 'https://github.com/binary-husky/gpt_academic', stars: 71787, lang: 'Python',
          desc: '论文阅读 / 润色 / 翻译的 LLM 工具集，支持 PDF 与 LaTeX 解析' },
        { name: 'wxyhgk/retain-pdf', url: 'https://github.com/wxyhgk/retain-pdf', stars: 2785, lang: 'Python',
          desc: '保留版面、公式与结构的 PDF 翻译，适合读英文论文' },
      ],
    },
    {
      id: 'ai',
      name: 'AI / 深度学习',
      desc: '教育技术 → 智能教育方向会用到；面试问「最近在学什么」也能接得住。',
      items: [
        { name: 'datawhalechina/hello-agents', url: 'https://github.com/datawhalechina/hello-agents', stars: 89950, lang: 'Python',
          desc: '《从零开始构建智能体》——智能体原理与实践教程' },
        { name: 'd2l-ai/d2l-zh', url: 'https://github.com/d2l-ai/d2l-zh', stars: 82996, lang: 'Python',
          desc: '《动手学深度学习》中文版：面向中文读者、能运行、可讨论' },
        { name: 'jackfrued/Python-100-Days', url: 'https://github.com/jackfrued/Python-100-Days', stars: 188214, lang: 'Python',
          desc: 'Python 100 天从新手到大师' },
      ],
    },
    {
      id: 'roadmap',
      name: '学习路线与综合',
      desc: '如果时间够、想把基础补扎实，这两份是长期路标。',
      items: [
        { name: 'ossu/computer-science', url: 'https://github.com/ossu/computer-science', stars: 213397, lang: 'Markdown',
          desc: '免费自学计算机科学的完整路径' },
        { name: 'justjavac/free-programming-books-zh_CN', url: 'https://github.com/justjavac/free-programming-books-zh_CN', stars: 119827, lang: 'Markdown',
          desc: '免费的计算机编程类中文书籍' },
      ],
    },
  ],
};
