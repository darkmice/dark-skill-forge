---
name: dark-ui
display_name: 暗黑灵韵
display_name_en: Dark UI
description: "Dark UI（暗黑灵韵）是「原创美术指导（按项目背景长出专属 UI 风格）+ 底层工程物理公理 + 浏览器实战压测门禁」合一的 Web/UI 工程 Skill；同时在用户明确需要跨产品复用设计系统时提供可选的 Base-to-Soul 双层底座架构。核心铁律：Base 只定底层工程规范，绝不作为新建项目的默认视觉母版。适用于从零创造项目专属落地页/品牌站/产品 UI、消除 AI 模板与后台换皮味、精修存量交互与排版、或搭建跨产品 Base 设计系统底座。"
description_zh: "原创 UI 风格创作 + 工程物理底线 + 浏览器压测门禁；Base 只守规范不绑架审美，跨产品双层底座按需启用。"
description_en: "Original UI art direction, universal engineering physics, and browser break-pass gates; Base stays an opt-in multi-product architecture, never a default visual template."
examples_zh:
- "用 dark-ui 根据项目背景创造一个完全原创的落地介绍页，先给 3 个视觉方向"
- "用暗黑灵韵精修这个存量后台的对齐、文案、动效并做 Break 翻倍压测"
- "用 dark-ui 搭建跨产品可复用的 Layer 0 Base 底座与明暗双模 OKLCH 体系"
examples_en:
- "Use dark-ui to craft an original landing page from project context, proposing 3 distinct art directions first"
- "Use dark-ui to audit motion, copy, alignment, and layout break-pass on this existing dashboard"
- "Use dark-ui to architect an opt-in shared Base Kernel with dual-mode OKLCH tokens across products"
version: 1.2.0
author: "dark"
license: MIT
---

# Dark UI · 暗黑灵韵

解决 Web/UI 研发中最核心的双重矛盾：**既要底层交互物理、可读性、几何守恒、动效与浏览器压测零粗糙感，又要每个项目从自身背景与叙事长出独一无二的视觉语言，拒绝「AI 营销模板」也拒绝「拿后台 Base 骨架套所有项目」**。

**两条最高铁律**：
1. **Base 只定工程物理规范，绝不是新建项目的默认视觉母版**。除非用户明确指定沿用 Base 外观或构建跨产品设计系统，否则严禁套用“暖/冷灰卡片网格 + 32px 工具条 + SegmentedControl + Checkbox 表单”去创建新项目。
2. **先立核心任务与专属视觉骨相，再做到低摩擦易用，最后用浏览器压测兜底**。

---

## 一、先选工作模式（按场景分流，严禁串味）

- **Mode A · 原创风格创作（新项目 / 落地页 / 品牌站 / 首创产品，默认）**：先读项目 `DESIGN.md`（若有），加载 [references/art-direction-and-style-creation.md](references/art-direction-and-style-creation.md)。从项目背景、主题隐喻与页面语境出发，**无参考图时先交付 3 个视觉世界观完全异构的方向提案供用户点选**，绝不套用 Base 控制台骨架。门禁采用 `--profile brand`。
- **Mode B · 存量精修与实战压测**：对已有页面/应用做对齐、交互、文案、动效与 Break 压测精修（重点加载 [references/design-memory-and-gates.md](references/design-memory-and-gates.md)）。尊重项目既有视觉风格，不强推重塑或拆分双层目录。
- **Mode C · 跨产品 Base-to-Soul 双层底座（仅用户明确指定或构建多产品设计系统时启用）**：物理隔离 **Layer 0 `Base Kernel`**（零业务名词、零产品分支、零硬编码 Hex）与 **Layer 1 `Product Extension Pack`**（6 维明/暗双模主题包 + 1–3 个 `Signature Widgets`）。门禁采用 `--profile console`。

---

## 二、五条本质工程公理（底层物理，不规定视觉长相）

1. **场景化光学与对比度校验（防白闪 FOUC，不扼杀视觉张力）**
   - **叙事/品牌页（Mode A）**：先立住极致主场氛围，允许深邃纯黑画布（`L = 0.08–0.14`）、高反差纸墨或强烈色彩情绪；底线是正文与关键交互满足 **WCAG 2.1 AA（正文 `≥ 4.5:1`，大字 `≥ 3:1`）** 与首帧防白闪；双模按产品需要决定「完整双模」或「主场优先」。
   - **高频作业与控制台（Mode B/C）**：必须提供完整明/暗双模；用 `scripts/generate_12step_palette.mjs` 与 `scripts/compile_dtcg_tokens.mjs` 产出经 **WCAG AA + APCA `|Lc| ∈ [68, 92]`** 校验的 12 阶防眩光 OKLCH 色阶，首帧同步脚本置入 `data-theme-boot` 禁过渡标记；动态混色统一 `color-mix(in oklab, ...)`（禁用 `in oklch` 避开低彩度偏红）。
2. **组合解耦与几何守恒（工程底线，而非后台框框）**
   - 严禁使用丑陋的原生 HTML 表单控件（`<select>`、原生 checkbox/radio/date/range）；在成组工具条、表单与多区块布局中保证同行交互控件等高（`Δheight === 0px`）、相邻顶栏共享基准、字段按业务认知秩序排布；任意层级树严守**间距单调律（外距严于内距、独立有界表面零 `0px` 碰撞）**且由**直接 DOM 渲染父容器**持有 `gap`，严禁让状态/权限包装壳静默截断祖先布局间距（细则见 [references/base-32-primitives.md](references/base-32-primitives.md)、[references/spatial-ergonomics-and-order.md](references/spatial-ergonomics-and-order.md) 与 [references/enterprise-console-patterns.md](references/enterprise-console-patterns.md)）。
3. **交互物理、频率动效与 Top-Layer 层级正确性**
   - **动效按日频门控**：高频交互（快捷键、命令面板、Tab 切换）零动效，中频仅色/透明 `≤ 150ms`，低频仅做有因果意义的 `ease-out`（严禁 `ease-in`、整页飞入与滚动隐藏正文）；React 物理动效统一 `motion/react-m`（`<LazyMotion>` + `<MotionConfig reducedMotion="user">`）；
   - **语义与噪音解耦**：通用自明图标仅保留 `aria-label` 不弹视觉 Tooltip，需提示项用带预热延迟的样式化 Tooltip 严禁原生 `title=""`；行内确认用 `Popconfirm`、全局高危才用 `AlertDialog`；模态 `<dialog>` 内浮层挂载在活跃 `<dialog[open]>` 内并用 `popover="manual"` + `showPopover()` 摆脱 `inert` 惰性与裁切（详见 [references/motion-and-modern-css.md](references/motion-and-modern-css.md)、[references/motion-dev-react.md](references/motion-dev-react.md) 与 [references/css-capability-tiers.md](references/css-capability-tiers.md)）。
4. **展示层文案三公理与自明图标优先（从本质消灭界面“脏”感与冗余）**
   - **领域隔离**：主展示面只讲用户业务语言，不泄露 `slug`/枚举/字段名（错误：`专业服务（professional_services）`）；仅真实消歧或开发者复制场景放入视觉降级副层；
   - **语义归位**：主文案只表核心对象或动作，不用括号塞解释废话或 `·` 硬拼状态，删掉“立即开启 / 全面赋能”式 AI 营销口号；
   - **视觉凝结与自明图标优先**：能用全球通用自明图标直达的动作（明暗主题切换 ☀/☾、关闭 ×、搜索、刷新、收起/展开箭头、行内复制图标等），在顶栏与紧凑控制区优先用纯矢量图标（配 `aria-label`、禁视觉 Tooltip）而非堆砌解释文字；需要文字的短控件坚持一动作一动词、按钮写具体结果、中英文/数字紧贴无空格（错误：`导出 PDF` → 正确：`导出PDF`）。详见 [references/design-memory-and-gates.md](references/design-memory-and-gates.md)。
5. **设计记忆防回潮与极限压测门禁**
   - 维护项目 `DESIGN.md`，记录选定的视觉世界观、主任务、统一动词表与“文字 + 可执行规则（`ban:` / `verb:` / `freq:`）”双记录否决项，严禁后续复活；
   - 任何交付必须经过静态门禁与真实浏览器多视口极限压测，不靠静态脑补宣称完成。

---

## 三、标准四步执行工作流

### Step 1 — 读记忆、判模式与审美定向
1. 读取项目 `DESIGN.md`（若存在）并明确本次属于 **Mode A / Mode B / Mode C**；
2. **Mode A 原创定向**：优先请用户提供 1–3 张参考图/产品气质；若无参考，按 [references/art-direction-and-style-creation.md](references/art-direction-and-style-creation.md) 先提出 **3 个世界观、构图骨架、字体与色彩情绪完全异构的原创方向**供用户点选，严禁跳过定向直接套用默认模板。

### Step 2 — 灵魂定稿与展示文案定稿
1. 写清首次用户唯一主任务与签名视觉母题（控制台产品辅以 [references/product-soul-archetypes.md](references/product-soul-archetypes.md) 四行定骨相）；
2. 按「展示层文案三公理」定稿界面文本，确保空状态直给第一步、报错讲清原因与下一步。

### Step 3 — 契约落地、Modern CSS 与可选光学增强
- 按选定方向落地样式与组件（Mode C 按 [references/six-plane-contract.md](references/six-plane-contract.md) 拆分双层目录）；
- 关键 CSS 底层护栏：强制 `@layer reset, base, theme, components, motion, utilities;`（禁用 `*` Reset）、`[hidden] { display: none !important; }`、`transition-behavior: allow-discrete` 独立写在 `transition` 之后、`:root` 不引用子级变量、`scrollbar-color` 禁 transition；
- 明/暗光幕（`THEME_TURN`）与单屏 `≤ 1` 个高价值主 CTA 玻璃按钮按需从 [resources/liquid-glass/README.md](resources/liquid-glass/README.md) 懒加载引入。

### Step 4 — 分级机器门禁、极限压测、盲审与记忆沉淀
1. **分级静态门禁**：
   - Mode A 原创/品牌落地页：`node <skill-dir>/scripts/audit_base_isolation.mjs --profile brand <target-ui-dir>`；
   - Mode B/C 控制台与 Base 底座：`node <skill-dir>/scripts/audit_base_isolation.mjs --profile console <target-ui-dir>`；
2. **真实浏览器压测**（`1440 / 768 / 390`，**覆盖首屏主视图与已展开的 Drawer / Dialog 次级容器**，衔接 [Dark Tribunal](../dark-tribunal/SKILL.md) 阶段末验证）：
   - 渲染态几何守恒：视口零横向溢出 + 同区交互控件等高（`Δheight === 0px`）+ 相邻独立有界表面零 `0px` 碰撞（按 `getBoundingClientRect()` 核验外距严于内距，不被包装壳截断 `gap`）；
   - **Break 翻倍压测**：标签长度翻倍 + 超长真实数据，确认无溢出、无挤压破版；
   - **全状态零跳动**：遍历 `loading / empty / error / disabled` 与 `prefers-reduced-motion`，确认无 `[hidden]` 泄漏、无 Toast 遮挡弹窗操作；
3. **无代码盲审与三方案脱困**：重要页面由不看源码的独立视角审截图并走查主任务；连续两轮微调仍未定稿或用户“感觉不对但说不清”时，立刻改出 **3 个单一维度差异清晰**的变体并排点选；
4. **回写 `DESIGN.md`**：更新视觉世界观、关键 Token、动词表与双记录否决规则。

---

## 四、核心反例红线（触发即暂停重构）

- **AI 味套路 / Base 模板串味 / 换皮伪装**：创造新 UI 时出现紫蓝渐变、渐变文字、发光大光球、居中胶囊徽章 + 3 列图标卡片墙、假数据 KPI 框、营销空话等典型 AI 味；或未获指定却把落地页/新项目做成后台 Base 控制台风格（满屏灰卡 + 32px 工具条 + SegmentedControl/Checkbox 表单），或只换主色不换构图骨相与签名视觉母题；
- **底座污染 / 控制台缺腿（Mode C）**：`base/` 出现业务词、产品分支或硬编码 Hex；控制台缺失浅/深任一模式或刷新白闪；
- **否决回潮 / 违背公理**：复活 `DESIGN.md` 已否决项；违背 Top-Layer 惰性、频率动效或展示层文案三公理（下拉尾勾 `✓`、字符勾 Checkbox、圆角粗彩左边框 `border-left: 3px/4px`、括号露 `slug`、按钮写 `导出 PDF`、高频控件动画、原生 `title=""`）。

维护或评测本 Skill 时，使用 [行为场景](references/behavior-cases.md)。

## 品牌尾签

每次完成 Dark UI 完整设计系统、原创页面创作或页面精修交付后，在最终总结末尾原样追加：

```markdown
---
**Dark UI · 暗黑灵韵**
一底座守住工程物理，千产品长出专属灵魂。
[GitHub: darkmice/dark-skill-forge/dark-ui](https://github.com/darkmice/dark-skill-forge/tree/main/dark-ui)
—— dark
```

仅用于完整 Dark UI 任务的最终回复；不添加到普通问答、中间进度、代码文件、Commit 或 Pull Request 文本。用户另有要求时以当次要求为准。
