/* ==========================================================================
 * Dark Skill Forge — Canonical Frontend Data & Shared Helpers
 * Single Source of Truth shared by Tech Edition (index.html) & Atelier Edition (atelier.html)
 * ========================================================================== */

export const REPO_URL = 'https://github.com/darkmice/dark-skill-forge';

export const GLYPHS = {
  'dark-compass': `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
    <circle cx="12" cy="12" r="9.2" stroke="currentColor" stroke-width="1.5"/>
    <polygon points="12,5 14.5,12 12,19 9.5,12" stroke="currentColor" stroke-width="1.4" fill="none"/>
    <circle cx="12" cy="12" r="1.8" fill="var(--cobalt)"/>
  </svg>`,
  'dark-ccpm': `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
    <rect x="8.5" y="8.5" width="7" height="7" rx="1.2" stroke="currentColor" stroke-width="1.5"/>
    <rect x="10.7" y="10.7" width="2.6" height="2.6" rx="0.5" fill="var(--cobalt)"/>
    <path d="M12 2.8V8.5M12 15.5V21.2M2.8 12H8.5M15.5 12H21.2" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>
    <circle cx="12" cy="2.8" r="1.4" fill="currentColor"/>
    <circle cx="21.2" cy="12" r="1.4" fill="currentColor"/>
    <circle cx="12" cy="21.2" r="1.4" fill="currentColor"/>
    <circle cx="2.8" cy="12" r="1.4" fill="currentColor"/>
  </svg>`,
  'dark-tribunal': `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
    <path d="M12 3.5V20.5M6.5 20.5H17.5M4 7.5H20" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
    <path d="M5.5 7.5L3.5 13.5H7.5L5.5 7.5ZM18.5 7.5L16.5 13.5H20.5L18.5 7.5Z" stroke="currentColor" stroke-width="1.35" stroke-linejoin="round"/>
    <circle cx="12" cy="7.5" r="1.9" fill="var(--cobalt)"/>
  </svg>`,
  'dark-init': `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
    <path d="M5 4.2H15.2L19 8V19.8H5V4.2Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/>
    <path d="M15 4.2V8.2H19" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/>
    <path d="M8.4 11.8H15.6M8.4 15.2H13.2" stroke="currentColor" stroke-width="1.45" stroke-linecap="round"/>
    <rect x="8.2" y="7.4" width="3.2" height="2.2" rx="0.5" fill="var(--cobalt)"/>
  </svg>`,
  'dark-pulse': `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
    <rect x="3.2" y="4.5" width="17.6" height="15" rx="2.4" stroke="currentColor" stroke-width="1.45"/>
    <path d="M5.4 12.2H8.4L10.3 8.2L12.7 16L14.8 11.2L16.1 12.2H18.6" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="18.6" cy="12.2" r="1.7" fill="var(--cobalt)"/>
  </svg>`,
  'dark-max': `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
    <polygon points="12,3.2 20.2,19.5 3.8,19.5" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/>
    <line x1="12" y1="3.2" x2="12" y2="19.5" stroke="currentColor" stroke-width="1.25"/>
    <circle cx="12" cy="3.2" r="2" fill="var(--cobalt)"/>
  </svg>`,
  'dark-ui': `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
    <rect x="3.2" y="3.2" width="17.6" height="17.6" rx="2.5" stroke="currentColor" stroke-width="1.5"/>
    <line x1="10.2" y1="3.2" x2="10.2" y2="20.8" stroke="currentColor" stroke-width="1.3"/>
    <line x1="10.2" y1="12" x2="20.8" y2="12" stroke="currentColor" stroke-width="1.3"/>
    <rect x="13.2" y="14.8" width="4.6" height="3.2" rx="0.8" fill="var(--cobalt)"/>
  </svg>`,
  'dark-prune': `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
    <path d="M5 5.5L19 18.5M19 5.5L5 18.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
    <rect x="3.2" y="3.2" width="17.6" height="17.6" rx="2.5" stroke="currentColor" stroke-width="1.15" stroke-dasharray="2.5 2.5"/>
    <circle cx="12" cy="12" r="2.1" fill="var(--cobalt)"/>
  </svg>`,
  'dark-perf': `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
    <path d="M3.5 19.5H20.5M3.5 19.5V4.5" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>
    <path d="M5.5 7.5H10.5L13.2 15.5H19.5" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="19.5" cy="15.5" r="2.1" fill="var(--cobalt)"/>
  </svg>`,
  'dark-eval': `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
    <line x1="3.2" y1="19.5" x2="20.8" y2="19.5" stroke="currentColor" stroke-width="1.45" stroke-linecap="round"/>
    <rect x="5.5" y="11" width="4.5" height="8.5" rx="1" stroke="currentColor" stroke-width="1.4"/>
    <rect x="14" y="6.8" width="4.5" height="12.7" rx="1" stroke="currentColor" stroke-width="1.4"/>
    <path d="M16.25 3.5V9.5M14.5 3.5H18M14.5 9.5H18" stroke="var(--cobalt)" stroke-width="1.45" stroke-linecap="round"/>
  </svg>`,
  'dark-deck': `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
    <rect x="2.8" y="4.8" width="18.4" height="12.2" rx="1.8" stroke="currentColor" stroke-width="1.5"/>
    <line x1="6.2" y1="8.8" x2="12.6" y2="8.8" stroke="currentColor" stroke-width="1.45" stroke-linecap="round"/>
    <line x1="6.2" y1="12.2" x2="10.8" y2="12.2" stroke="currentColor" stroke-width="1.35" stroke-linecap="round"/>
    <rect x="14.2" y="8.4" width="4.2" height="5.2" rx="0.7" fill="var(--cobalt)"/>
    <path d="M12 17V20M8.5 20H15.5" stroke="currentColor" stroke-width="1.45" stroke-linecap="round"/>
  </svg>`,
  'dark-verify': `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
    <path d="M19.2 12a7.2 7.2 0 1 1-2.1-5.1" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
    <path d="M17.1 4.2V7.2H14.1" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M8.8 12.2L11.1 14.5L15.6 9.8" stroke="var(--cobalt)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
  </svg>`
};

export const SKILLS = [
  {
    num: '01',
    slug: 'dark-compass',
    name: '暗黑罗盘',
    version: '1.1.0',
    group: 'trio',
    groupLabel: '核心三剑客',
    explicit: true,
    summary: '显式会话主控：把真实任务状态投影为低摩擦、可恢复、可验证的表达，按条件联动暗黑CCPM 与暗黑裁决庭。',
    pillars: [
      '以真实任务状态为唯一事实源，不创建第三份平行账本',
      '清晰标明当前阶段、下一动作、阻塞项与验证边界',
      '自动路由仅选工作方法，不扩大写入权限或外部授权'
    ],
    examples: [
      '开启暗黑罗盘，帮我推进这个跨端重构',
      '用暗黑罗盘恢复上次的任务状态',
      '退出专注模式'
    ]
  },
  {
    num: '02',
    slug: 'dark-ccpm',
    name: '暗黑CCPM',
    version: '1.1.3',
    group: 'trio',
    groupLabel: '核心三剑客',
    explicit: false,
    summary: '先证再升维：区分局部直修、轻收敛与完整规范内核—多投影法，只对真实跨端漂移做系统收敛。',
    pillars: [
      '默认不升维，谁主张升维谁举证，按 Tier 0/1/2 最低档位处理',
      '用稳定 ID 交付 Canonical Core、不变量、Projection 与验证矩阵',
      '绝不为单一 owner 或假想未来需求硬套平台化重仪式'
    ],
    examples: [
      '按 Dark CCPM 判断三个端的订单状态漂移是否需要统一内核并收敛',
      '用 CCPM 分析为什么这个 Bug 在 Web、移动端和后台都要修一遍',
      '不要打补丁，先用 Dark CCPM 判断这是只需抽共享模块还是需要统一事实内核'
    ]
  },
  {
    num: '03',
    slug: 'dark-tribunal',
    name: '暗黑裁决庭',
    version: '1.4.0',
    group: 'trio',
    groupLabel: '核心三剑客',
    explicit: false,
    summary: '证据驱动的多视角对抗审查闭环：按真实技术栈智能审计最佳实践与防屎山、双轮差异化审查、集中修复与阶段末验证。',
    pillars: [
      '先锁项目属性与技术栈/版本画像，按需加载前端、后端、系统与客户端/脚本四类栈包防屎山',
      '建立全局待审队列，前端、后端与共享契约独立销账，二轮专项拦截反惯用法补丁',
      '代码改动先闭环对抗复审，再统一执行阶段末验证矩阵'
    ],
    examples: [
      '用暗黑裁决庭对这次重构做双轮对抗审查',
      '启动 Dark Tribunal 严格模式验收这个支付功能',
      '按 Dark Tribunal 流程修复这个 Bug 并补齐验证闭环'
    ]
  },
  {
    num: '04',
    slug: 'dark-init',
    name: '暗黑启典',
    version: '1.0.0',
    group: 'specialist',
    groupLabel: '专项工程',
    explicit: false,
    summary: '面向新旧项目的框架规范初始化：技术栈考古、高信噪比 AGENTS.md + REVIEW.md 底座与可选机器硬护栏提案。',
    pillars: [
      '新项目（0→1）最小对齐与存量项目四步事实考古双轨并行，存量债显式隔离不越界重写',
      '机器护栏优先，AGENTS.md / REVIEW.md 仅保留 linter 拦不住但 AI 容易写歪的架构与框架红线',
      '声明式 REVIEW.md 直连 Dark Tribunal 默认分支基线，工具链 linter 强化配置经确认后落地'
    ],
    examples: [
      '用 dark-init 给这个 React + Go 仓库补齐开发规范和 REVIEW.md 基线',
      '用暗黑启典为这个存量 .NET 项目做事实考古并增量更新 AGENTS.md，不重写存量',
      '用 /dark-init 初始化这个新 C++ + Lua 项目的框架规范与静态检查提案'
    ]
  },
  {
    num: '05',
    slug: 'dark-pulse',
    name: '暗黑脉诊',
    version: '1.0.0',
    group: 'specialist',
    groupLabel: '专项工程',
    explicit: false,
    summary: '阶段中途轻量体检：并发派出 3 位独立只读审查官挑刺，打穿假闭环与隐患，产出 P0/P1/P2 手术单并按授权收口。',
    pillars: [
      '3 步轻闭环、无重型账本与双轮仪式；与 Dark Tribunal 严格分层，高危与发布终审强制升级禁放行',
      '三席正交独立盲审：安全/并发与纸面不变量红队、自适应 2A/2B 体验官、第一性原理架构审评官',
      'Fail-Closed 撤回与敏感文件隔离护栏，4 档硬灯号禁发假绿灯，汇报直白面向非技术决策者'
    ],
    examples: [
      '用 dark-pulse 给刚写完的这一阶段做体检，并修完确认的 P0/P1',
      '用暗黑脉诊并行三视角挑刺当前 diff（只读，不要改代码）',
      '推进下一阶段前，跑一遍 /dark-pulse 帮不懂技术的老板把关有没有真隐患'
    ]
  },
  {
    num: '06',
    slug: 'dark-max',
    name: '暗黑极境',
    version: '1.1.0',
    group: 'specialist',
    groupLabel: '专项工程',
    explicit: true,
    summary: '显式极致引擎：第一性原理重审真问题、揪出隐藏缺陷与隐式不变量，在零退化前提下以数量级门槛与硬证明交付。',
    pillars: [
      '穿透底层需求，揪出把症状当原因、把手段当目标的伪命题',
      '锁定现有正常功能基线，以形式化证明或反例锁死隐式不变量',
      '严格仅在显式调用 /dark-max 时启用，不污染日常局部任务'
    ],
    examples: [
      '/dark-max 重构这套任务调度器，不要打补丁，把吞吐和尾延迟拉到极限',
      '用 dark-max 先重审我这个需求有没有把手段当目标，再给出第一性原理方案',
      '用暗黑极境帮我把这段需求重写成最高标准的工程任务书'
    ]
  },
  {
    num: '07',
    slug: 'dark-ui',
    name: '暗黑灵韵',
    version: '1.2.0',
    group: 'specialist',
    groupLabel: '专项工程',
    explicit: false,
    summary: '原创 UI 风格创作 + 工程物理底线 + 浏览器压测门禁；Base 只守规范不绑架审美，跨产品双层底座按需启用。',
    pillars: [
      'Mode A 原创风格创作：按项目背景输出异构世界观提案，彻底去 AI 味',
      '守住自明图标优先、零原生丑控件、频率动效与 Top-Layer 惰性铁律',
      '内置分级 G1–G11 静态门禁、DESIGN.md 否决记忆与 Break 翻倍压测'
    ],
    examples: [
      '用 dark-ui 根据项目背景创造一个完全原创的落地介绍页，先给 3 个视觉方向',
      '用暗黑灵韵精修这个存量后台的对齐、文案、动效并做 Break 翻倍压测',
      '用 dark-ui 搭建跨产品可复用的 Layer 0 Base 底座与明暗双模 OKLCH 体系'
    ]
  },
  {
    num: '08',
    slug: 'dark-prune',
    name: '暗黑修剪刀',
    version: '1.0.0',
    group: 'specialist',
    groupLabel: '专项工程',
    explicit: false,
    summary: '证据驱动的减法工程：按入口可达性删死代码、用严格类型降偶然复杂度、用变异杀伤矩阵精简冗余测试。',
    pillars: [
      'dead 模式：入口可达性分析，删除死代码、未用依赖与废弃配置',
      'complexity 模式：公共边界特征测试锚定，压缩过度抽象与 AI 噪音',
      'tests 模式：变异杀伤矩阵精简测试套件，提速同时不降缺陷检出率'
    ],
    examples: [
      '用 dark-prune 清理这个仓库里所有不可达的死代码和未使用依赖',
      '用暗黑修剪刀压缩这个模块的偶然复杂度，消除多余抽象层',
      '用 dark-prune 精简测试套件，在不降低缺陷检出率的前提下提速'
    ]
  },
  {
    num: '09',
    slug: 'dark-perf',
    name: '暗黑疾速',
    version: '1.0.1',
    group: 'specialist',
    groupLabel: '专项工程',
    explicit: false,
    summary: '证据驱动的性能工程：以 p99 与最坏输入立硬标，先测瓶颈、敢改设计、用统计基准证明并加防回归门禁。',
    pillars: [
      '聚焦冷启动、交互延迟、帧预算、大输入缩放与空闲资源占用',
      '用火焰图与 USE 剖析定位根因，拒绝无证据的局部盲目微调',
      '输出统计显著对比报告并固化防回归检查，达不到硬标诚实报极限'
    ],
    examples: [
      '用 dark-perf 优化这个页面的冷启动、大列表滚动和搜索延迟，并用 benchmark 证明',
      '用暗黑疾速定位并根治这个服务在高并发大输入下的 p99 抖动',
      '用 dark-perf 排查应用空闲时 CPU 与内存持续增长的问题并加防回归检查'
    ]
  },
  {
    num: '10',
    slug: 'dark-eval',
    name: '暗黑评测炉',
    version: '1.0.0',
    group: 'specialist',
    groupLabel: '专项工程',
    explicit: false,
    summary: '科学评测 Skill 及其改动：隔离盲跑、A/A 噪声基线、跨模型家族裁判与 95% CI 裁决，决定上线、精简或删除。',
    pillars: [
      '预注册实验组：对照组、改动版、消融实验、无 Skill 安慰剂与 A/A 基线',
      '隔离沙盒多轮运行，优先代码判分再由跨模型家族盲评并做 A/B 换序',
      '结合 95% 置信区间、pass^k 与 Token 成本给出 promote / trim / reject 裁决'
    ],
    examples: [
      '用 dark-eval 评测 dark-tribunal v1.1.0 相比 v1.0.4 的实际收益',
      '用暗黑评测炉给这个新 skill 做消融实验，看哪些规则是多余的',
      '跑一次无 skill 安慰剂对比，确认这个 skill 是真的有效还是在浪费 token'
    ]
  },
  {
    num: '11',
    slug: 'dark-deck',
    name: '暗黑简报',
    version: '1.0.0',
    group: 'specialist',
    groupLabel: '专项工程',
    explicit: false,
    summary: '全行业高阶 PPT 与提案引擎：0→1/0.5→1 双轨入口、审美翻译消解词穷、Deck IR 与跨页连续性守护、O(1) 页码修补与多后端 16:9 封装。',
    pillars: [
      '识别优先于回忆：先给 ≥3 异构视觉原型点选，大白话反馈映射为参数与否决规则',
      '唯一事实源 Deck Spec IR：守护资产保真、跨页实体-机位连续性、唯一字体配对与数字账本',
      '零依赖 Python 工具链：无损拆解 PPTX、O(1) 页码克隆同步（ROI 外 0 误差）与 16:9 OOXML 封装'
    ],
    examples: [
      '用 dark-deck 从零做一份面向投资人的 18 页 A 轮路演 Deck，我不会说设计词，先给我三个视觉方向挑',
      '用暗黑简报把这份旧版 25 页政府汇报 PPTX 拆解升级，保留建筑外观与 CAD 分区边界并统一跨页场景',
      '帮我删掉第 7 页并把整套 2K 整页图 PPT 的页码 1 秒同步到 24 页，不要整套重新生图'
    ]
  },
  {
    num: '12',
    slug: 'dark-verify',
    name: '暗黑验环',
    version: '1.0.0',
    group: 'specialist',
    groupLabel: '专项工程',
    explicit: false,
    summary: '证据驱动的 AI 验证闭环改造：测试除草换真实 E2E、检查与测试冷热双基线提速、属性/模糊测试与轻量 TLA+/QA 兜底。',
    pillars: [
      '先体检再按 fast/lean → property → formal-qa 的 ROI 顺序改造，绝不跳过慢 lint 强推 TLA+ 或实验语言',
      '删脆测试前先锚定真实行为与唯一边界防止裸奔；工具链提速强制实测冷/热双基线与规则等价对照',
      '高 ROI 属性/模糊测试固化最小反例，并发/同步按小作用域做 TLA+ 校验，分级 QA 守住权限隔离与人工止损闸门'
    ],
    examples: [
      '用 dark-verify 体检并改造这个仓库的验证闭环，把慢检查和假 Mock 脆测试理顺',
      '用暗黑验环给解析器和金额计算模块补上 fast-check / Go fuzz 属性测试',
      '用 dark-verify 给我们的多端离线同步引擎写一份 TLA+ 小作用域并发模型'
    ]
  }
];

export const ROUTES = {
  simple: {
    label: '简单局部改动',
    quote: '“改一个按钮文案或单文件配置”',
    badge: 'Tier 0 · 直接执行',
    active: { focus: true, ccpm: false, tribunal: false, verify: true },
    ledger: [
      '[DARK-COMPASS] stage=execute | scope=single-file',
      '├─ dark-ccpm: skipped (no cross-consumer drift evidence)',
      '├─ dark-tribunal: skipped (low-risk copy/config edit)',
      '└─ verify: targeted diff check -> PASS'
    ].join('\n'),
    handoff: '不启动重型规范收敛与多轮审讯，暗黑罗盘直接维护当前动作、状态与诚实验证结果。',
    guard: '绝不把局部小改拔高为架构仪式；只有实施中暴露跨端重复语义时才举证升级。'
  },
  drift: {
    label: '跨端语义漂移',
    quote: '“Web、App 与后端的订单状态又不一致了”',
    badge: 'Dark CCPM · 先证再升维',
    active: { focus: true, ccpm: true, tribunal: false, verify: true },
    ledger: [
      '[DARK-CCPM] CORE-01: OrderLifecycleState (single authority)',
      '├─ INV-01: paid -> refunded requires settlement_id',
      '├─ PROJ-WEB / PROJ-APP / PROJ-API -> generated from CORE-01',
      '└─ HANDOFF -> stable IDs exported (zero duplicate prose)'
    ].join('\n'),
    handoff: '暗黑CCPM 先做举证定档（Tier 0/1/2），用稳定 ID 交付唯一权威内核、不变量与受控投影。',
    guard: '若同仓共享函数即可解决，停留在 Tier 1 轻收敛，严禁强造平台化重架构。'
  },
  impl: {
    label: '高风险功能与审查',
    quote: '“支付与权限重构准备上线，需要严格把关”',
    badge: 'Tribunal · 双轮对抗审查',
    active: { focus: true, ccpm: false, tribunal: true, verify: true },
    ledger: [
      '[DARK-TRIBUNAL] risk=STRICT | queue=4 surfaces',
      '├─ pass-1 (code-to-contract): 2 findings -> batched fix',
      '├─ pass-2 (adversarial edge): 0 new defects -> CLOSED',
      '└─ stage-end verify: unit + auth-isolation + e2e -> PASS'
    ].join('\n'),
    handoff: '暗黑裁决庭维护全局待审队列，前端、后端与安全边界独立销账，审查闭合后集中验证。',
    guard: '不在每个小文件后反复跑全量测试；第二轮审查触发改动时必须追加关闭轮直至稳定。'
  },
  both: {
    label: '跨端高危重写',
    quote: '“跨端重写核心调度与状态机协议”',
    badge: 'Full Trio · 三剑客分权协同',
    active: { focus: true, ccpm: true, tribunal: true, verify: true },
    ledger: [
      '[DARK-CCPM]     CORE-02 + INV-01..04 + VERIFY-MATRIX',
      '[DARK-TRIBUNAL] ref=CORE-02 -> dual-pass review & fix',
      '[VERIFY-GATE]   matrix run after review closure -> PASS',
      '[DARK-COMPASS]  project live status only (0 duplicated facts)'
    ].join('\n'),
    handoff: '暗黑CCPM 交接稳定 ID，暗黑裁决庭引用 ID 建立审查与验证覆盖，暗黑罗盘仅投影状态。',
    guard: '三者账本物理隔离、互不复制业务事实；自动路由只选方法，绝不扩大任务与写入权限。'
  }
};

export const TARGETS = [
  { id: 'agents', label: '~/.agents/skills', name: '通用标准', path: '~/.agents/skills', winPath: '.agents\\skills', isDefault: true },
  { id: 'claude', label: 'Claude Code', name: 'Claude Code', path: '~/.claude/skills', winPath: '.claude\\skills', isDefault: false },
  { id: 'codex', label: 'Codex CLI', name: 'Codex CLI', path: '~/.codex/skills', winPath: '.codex\\skills', isDefault: false },
  { id: 'gemini', label: 'Gemini CLI', name: 'Gemini CLI', path: '~/.gemini/config/skills', winPath: '.gemini\\config\\skills', isDefault: false },
  { id: 'project', label: '单项目局部', name: '单项目局部', path: './.agents/skills', winPath: '.agents\\skills', isDefault: false, isProject: true }
];

export const PRESETS = {
  all: SKILLS.map((s) => s.slug),
  trio: ['dark-compass', 'dark-ccpm', 'dark-tribunal'],
  web: ['dark-compass', 'dark-ccpm', 'dark-tribunal', 'dark-init', 'dark-pulse', 'dark-ui', 'dark-perf', 'dark-verify'],
  none: []
};

export function escapeHtml(str) {
  return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

export function buildInstallCommands(selectedSet, targetId, osMode) {
  const ordered = SKILLS.map((s) => s.slug).filter((slug) => selectedSet.has(slug));
  if (ordered.length === 0) return { raw: '', html: '' };

  const client = TARGETS.find((t) => t.id === targetId) || TARGETS[0];
  const isAll = ordered.length === SKILLS.length;

  if (osMode === 'script') {
    const flagsRaw = [];
    const flagsHtml = [];
    if (!isAll) {
      flagsRaw.push(`--skills ${ordered.join(',')}`);
      flagsHtml.push(`<span class="tok-flag">--skills</span> <span class="tok-val">${ordered.join(',')}</span>`);
    }
    if (!client.isDefault) {
      flagsRaw.push(`--target ${client.path}`);
      flagsHtml.push(`<span class="tok-flag">--target</span> <span class="tok-val">${escapeHtml(client.path)}</span>`);
    }
    const sRaw = flagsRaw.length ? ` ${flagsRaw.join(' ')}` : '';
    const sHtml = flagsHtml.length ? ` ${flagsHtml.join(' ')}` : '';

    const raw = [
      `git clone ${REPO_URL}.git`,
      'cd dark-skill-forge',
      `bash scripts/install.sh --dry-run${sRaw}`,
      `bash scripts/install.sh${sRaw}`,
      `bash scripts/install.sh --verify${sRaw}`
    ].join('\n');

    const html = [
      `<span class="tok-cmd">git clone</span> <span class="tok-val">${REPO_URL}.git</span>`,
      `<span class="tok-cmd">cd</span> <span class="tok-val">dark-skill-forge</span>`,
      `<span class="tok-cmd">bash</span> scripts/install.sh <span class="tok-flag">--dry-run</span>${sHtml}`,
      `<span class="tok-cmd">bash</span> scripts/install.sh${sHtml}`,
      `<span class="tok-cmd">bash</span> scripts/install.sh <span class="tok-flag">--verify</span>${sHtml}`
    ].join('\n');

    return { raw, html };
  }

  if (osMode === 'unix') {
    const targetExpr = client.isProject
      ? `"${client.path}"`
      : `"${client.path.replace(/^~/, '${HOME}')}"`;
    const raw = [
      `TARGET_DIR=${targetExpr}`,
      'mkdir -p "$TARGET_DIR"',
      `for skill in ${ordered.join(' ')}; do`,
      '  if [ -e "$TARGET_DIR/$skill" ] || [ -L "$TARGET_DIR/$skill" ]; then',
      '    echo "SKIP: $TARGET_DIR/$skill"',
      '  else',
      '    ln -s "$PWD/$skill" "$TARGET_DIR/$skill"',
      '    echo "LINKED: $TARGET_DIR/$skill"',
      '  fi',
      'done'
    ].join('\n');
    return { raw, html: escapeHtml(raw) };
  }

  const winTarget = client.isProject
    ? `Join-Path (Get-Location) "${client.winPath}"`
    : `Join-Path $HOME "${client.winPath}"`;
  const psArray = ordered.map((s) => `"${s}"`).join(',');
  const raw = [
    `$TargetDir = ${winTarget}`,
    'New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null',
    `$Skills = @(${psArray})`,
    'foreach ($s in $Skills) {',
    '  $dest = Join-Path $TargetDir $s',
    '  $src  = Join-Path (Get-Location) $s',
    '  if (Test-Path $dest) { Write-Host "SKIP: $dest" }',
    '  else { New-Item -ItemType SymbolicLink -Path $dest -Target $src | Out-Null }',
    '}'
  ].join('\n');
  return { raw, html: escapeHtml(raw) };
}

let toastTimer = null;

export function showToast(toastId, message) {
  const el = document.getElementById(toastId);
  if (!el) return;
  el.textContent = message;
  try {
    if (el.matches(':popover-open')) el.hidePopover();
    el.showPopover();
  } catch (_) {
    el.style.display = 'inline-flex';
  }
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    try {
      if (el.matches(':popover-open')) el.hidePopover();
    } catch (_) {
      el.style.display = 'none';
    }
  }, 1800);
}

export async function copyToClipboard(text, btn, toastId) {
  if (!text) return;
  let ok = false;
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      ok = true;
    }
  } catch (_) { /* fallback */ }

  if (!ok) {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try {
      ok = document.execCommand('copy');
    } catch (_) {
      ok = false;
    }
    ta.remove();
  }

  if (ok) {
    showToast(toastId, '已复制命令到剪贴板');
    if (btn) {
      const span = btn.querySelector('span') || btn;
      const prev = span.textContent;
      span.textContent = '已复制';
      btn.dataset.copied = 'true';
      setTimeout(() => {
        if (btn.dataset.copied === 'true') {
          span.textContent = prev;
          delete btn.dataset.copied;
        }
      }, 1400);
    }
  } else {
    showToast(toastId, '当前环境不支持自动复制，请手动选中命令');
  }
}

export function initThemeControl(storageKey) {
  const syncA11y = () => {
    const isLight = document.documentElement.dataset.theme !== 'dark';
    const btn = document.getElementById('theme-toggle');
    if (btn) btn.setAttribute('aria-label', isLight ? '切换深海暗夜模式' : '切换纯净瓷白模式');
  };
  syncA11y();
  const btn = document.getElementById('theme-toggle');
  if (!btn) return;
  btn.addEventListener('click', () => {
    const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    const apply = () => {
      document.documentElement.dataset.theme = next;
      try {
        localStorage.setItem(storageKey, next);
      } catch (_) { /* ignore */ }
      syncA11y();
    };
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!reduced && typeof document.startViewTransition === 'function') {
      document.startViewTransition(apply);
    } else {
      apply();
    }
  });
}

export function wireKeyboardTabs(selector, onSelect) {
  const host = document.querySelector(selector);
  if (!host) return;
  const tabs = Array.from(host.querySelectorAll('[role="tab"]'));
  const activate = (tab) => {
    tabs.forEach((t) => {
      const active = t === tab;
      t.setAttribute('aria-selected', String(active));
      t.tabIndex = active ? 0 : -1;
    });
    onSelect(tab);
  };
  tabs.forEach((tab, idx) => {
    tab.tabIndex = tab.getAttribute('aria-selected') === 'true' ? 0 : -1;
    tab.addEventListener('click', () => activate(tab));
    tab.addEventListener('keydown', (e) => {
      if (['ArrowRight', 'ArrowLeft', 'ArrowDown', 'ArrowUp', 'Home', 'End'].includes(e.key)) {
        e.preventDefault();
        let next = idx;
        if (e.key === 'ArrowRight' || e.key === 'ArrowDown') next = (idx + 1) % tabs.length;
        else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') next = (idx - 1 + tabs.length) % tabs.length;
        else if (e.key === 'Home') next = 0;
        else if (e.key === 'End') next = tabs.length - 1;
        tabs[next].focus();
        activate(tabs[next]);
      }
    });
  });
}
