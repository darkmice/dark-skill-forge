---
name: dark-ui
display_name: 暗黑灵韵
display_name_en: Dark UI
description: "Dark UI（暗黑灵韵）是跨产品「统一 Base 底座 + 专属产品灵魂（6 维正交契约）」与浏览器实战门禁合一的 Web/UI 工程 Skill。建立在光学双模校验、无偏见组合插槽与几何守恒、频率门控动效与 Top-Layer 物理、展示层文案三公理、`DESIGN.md` 否决记忆与极限压测五大工程公理之上，按场景区分「单页/局部精修」与「跨产品双层底座架构」，适用于从零设计前端 Base 组件框架、消除通用 SaaS AI 换皮味、重构控制台与表单体验或做浏览器级 UI 质量验收；当用户调用 dark-ui 或要求“不要 AI 模板味”“千品千面”“设计系统底座”“UI 精修与压测”时使用。"
description_zh: "一底座、多产品灵魂的 Web/UI 架构与浏览器压测门禁：拒绝 AI 换皮，兼顾工程物理、审美记忆与极限压测。"
description_en: "Web/UI architecture combining a zero-bias Base Kernel, 6-plane Product Soul packs, DESIGN.md memory, frequency-gated motion, and browser break-pass gates."
examples_zh:
- "用 dark-ui 把这个后台从通用 SaaS 模板重构为贴合业务气质的专属 UI"
- "用暗黑灵韵搭建跨产品可复用的 Layer 0 Base 底座与明暗双模 OKLCH 体系"
- "用 dark-ui 对这个落地页和表单做文案翻倍压测、动效审计与交互精修"
examples_en:
- "Use dark-ui to redesign this generic SaaS dashboard into a distinctive product UI"
- "Use dark-ui to architect a shared Base Kernel with dual-mode OKLCH tokens"
- "Use dark-ui to audit motion, copy, and layout break-pass on this page"
version: 1.1.0
author: "dark"
license: MIT
---

# Dark UI · 暗黑灵韵

解决 Web/UI 研发中最核心的双重矛盾：**既要底层交互物理、明/暗标准、空间共面、动效与工程门禁高度复用且零粗糙感，又要每个产品长出贴合业务对象与人群气质的专属灵魂，拒绝「同款 SaaS 骨架刷油漆」**。

**优先级铁律：先解决用户核心任务，再做到低摩擦易用，最后追求高级视觉。** 视觉润色绝不掩盖破损的交互与失齐的几何。

---

## 一、先选工作模式（防过度工程化）

- **Mode A · 单页构建 / 存量精修**：新建单页/仪表盘或对现有页面做交互、视觉、动效与文案精修。先读项目 `DESIGN.md` 记忆，直接遵循下方五条工程公理与 Step 4 浏览器压测门禁（重点加载 [references/design-memory-and-gates.md](references/design-memory-and-gates.md)），无需强行拆分 `base/` 与 `themes/` 双层目录。
- **Mode B · 跨产品 Base-to-Soul 双层体系**：设计或改造跨多产品复用的设计系统底座与专属产品主题包。物理隔离 **Layer 0 `Base Kernel`**（零业务名词、零产品分支、零硬编码 Hex）与 **Layer 1 `Product Extension Pack`**（6 维明/暗双模主题包 + 1–3 个 `Signature Widgets` 专属特征组件）。

---

## 二、五条本质工程公理（具体细则与反例库见对应参考）

1. **光学双模与数学校验（严禁拍脑袋配色与白闪 FOUC）**
   - 任何产品必含完整浅色与深色语义值；用 `scripts/generate_12step_palette.mjs` 与 `scripts/compile_dtcg_tokens.mjs` 产出经 **WCAG 2.1 AA（≥ 4.5:1）+ APCA `|Lc| ∈ [68, 92]`** 校验的 12 阶 OKLCH 色阶与 W3C DTCG CSS；
   - 首帧前同步阻塞内联脚本写入主题与 `data-theme-boot` 禁过渡标记，彻底消除刷新白闪；动态调色混合统一用 `color-mix(in oklab, ...)`（禁用 `in oklch` 避开低彩度偏红）；原生桌面/移动端遵循平台 HIG/Material，不硬套 Web Token。
2. **无偏见组合插槽与几何守恒（反僵化 DOM 与空间失齐）**
   - Base 组件采用 **Compound Slots + 多态渲染（`asChild`/`render`）+ `data-*` 状态机**，覆盖 33 原语与零原生丑陋表单控件（详见 [references/base-32-primitives.md](references/base-32-primitives.md)）；
   - 由 `--radius`（同心嵌套）、`--scale`（单一控件高度阶梯 `28/32/36/40px`）、`--density` 三轴统一驱动：同工具条/控制区严格等高（`Δheight === 0px`）、相邻顶栏共享基准、字段按业务认知秩序排布且创建/编辑同序对称（含侧栏图标轨、表单亲密间距与字段级错误态标红细则，详见 [references/spatial-ergonomics-and-order.md](references/spatial-ergonomics-and-order.md) 与 [references/enterprise-console-patterns.md](references/enterprise-console-patterns.md)）。
3. **交互物理、频率动效与 Top-Layer 层级正确性**
   - **动效按日频门控**：高频交互（快捷键、命令面板、Tab 切换）零动效，中频仅色/透明 `≤ 150ms`，低频仅做有因果意义的 `ease-out`（严禁 `ease-in`、整页飞入与滚动藏内容）；React 物理动效统一 `motion/react-m`（`<LazyMotion>` + `<MotionConfig reducedMotion="user">`）；
   - **语义与噪音解耦**：通用自明图标仅保留 `aria-label` 不弹视觉 Tooltip，需提示项用带预热延迟的样式化 Tooltip 严禁原生 `title=""`；行内确认用轻量 `Popconfirm`、全局高危才用 `AlertDialog`；模态 `<dialog>` 内浮层必须挂载在活跃 `<dialog[open]>` 内并用 `popover="manual"` + `showPopover()` 摆脱 `inert` 惰性与裁切（详见 [references/motion-and-modern-css.md](references/motion-and-modern-css.md)、[references/motion-dev-react.md](references/motion-dev-react.md) 与 [references/css-capability-tiers.md](references/css-capability-tiers.md)）。
4. **展示层文案三公理（从本质消灭界面“脏”感）**
   - **领域隔离**：主展示面只讲用户业务语言，不泄露 `slug`/枚举/字段名（错误示例：`专业服务（professional_services）`）；仅真实消歧或开发者复制场景以视觉降级副层呈现；
   - **语义归位**：主文案只表核心对象或动作，不用括号塞解释废话或 `·` 硬拼状态（错误示例：`平台口径（不按领域过滤）`、`IP设计 · 默认`），状态/必填/说明各归其视觉层；
   - **视觉凝结**：短交互控件作为紧凑扫读词块，一动作一动词、按钮写具体结果、短控件内中英文/数字紧贴无空格（错误示例：`导出 PDF`、`AI 摘要` → 应写 `导出PDF`、`AI摘要`）。详见 [references/design-memory-and-gates.md](references/design-memory-and-gates.md)。
5. **设计记忆防回潮与极限压测门禁**
   - 维护项目 `DESIGN.md`，对用户每次否决的效果、文案或动效做“文字 + 可执行规则（`ban:` / `verb:` / `freq:`）”双记录，严禁后续复活；
   - 任何交付必须经过静态底座审计与真实浏览器多视口极限压测，不靠静态脑补宣称完成。

---

## 三、标准四步执行工作流

### Step 1 — 读设计记忆与零术语审美校准
1. 读取项目 `DESIGN.md`（已选基因、主任务、统一动词表与 `Rejected` 否决清单）；
2. 零术语校准：优先请用户提供 1–3 张参考截图/产品名反推 6 维契约；无参考时用同一 Base 渲染 2–3 个不同骨架物种的原型直选（严禁同骨架换色 Demo）。

### Step 2 — 产品灵魂推导与文案定稿
1. 4 行定骨相（详见 [references/product-soul-archetypes.md](references/product-soul-archetypes.md)）：`Domain Noun` / `Core Verb` / `User Archetype` / `Signature Widgets` + 写清首次用户唯一主任务；
2. 按「展示层文案三公理」定稿界面文本，确保空状态直给第一步、报错讲清原因与下一步。

### Step 3 — 契约落地、Modern CSS 与可选光学增强
- 按 [references/six-plane-contract.md](references/six-plane-contract.md) 与 [references/motion-and-modern-css.md](references/motion-and-modern-css.md) 落地；
- 关键 CSS 底层护栏：强制 `@layer reset, base, theme, components, motion, utilities;`（禁用 `*` Reset）、`transition-behavior: allow-discrete` 独立写在 `transition` 之后、`:root` 不引用子级变量、`scrollbar-color` 禁 transition；
- 明/暗光幕（`THEME_TURN`）与单屏 `≤ 1` 个高价值主 CTA 玻璃按钮按需从 [resources/liquid-glass/README.md](resources/liquid-glass/README.md) 懒加载引入，不污染 Layer 0。

### Step 4 — 机器门禁、极限压测、盲审与记忆沉淀
1. **静态门禁（G1–G11）**：`node <skill-dir>/scripts/audit_base_isolation.mjs <target-ui-dir>`；
2. **真实浏览器压测**（`1440 / 768 / 390` + 明/暗双模，衔接 [Dark Tribunal](../dark-tribunal/SKILL.md) 阶段末验证）：
   - DOM 等高断言（同区 `maxHeight - minHeight === 0px`、相邻顶栏 `Δheight === 0px`）；
   - **Break 翻倍压测**：标签长度翻倍 + 超长真实数据，确认无溢出、无挤压破版；
   - **全状态零跳动**：遍历 `loading / empty / error / disabled / offline`，确认 `CLS < 0.1`、键盘流与 `prefers-reduced-motion` 合规；
3. **无代码盲审与三方案脱困**：重要页面由不看源码的独立视角审截图并走查主任务；同一问题改了两轮仍未定稿或用户说“感觉不对但说不清”时，立刻改出 **3 个单一维度差异清晰**的变体并排点选；
4. **回写 `DESIGN.md`**：更新变更 Token、动词表与双记录否决规则。

---

## 四、核心反例红线（触发即暂停重构）

- **换皮伪装 / 底座污染 / 单模缺腿**：切产品包只换色未换骨相与专属组件；`base/` 出现业务词、产品分支或硬编码 Hex；缺失浅/深任一模式或刷新白闪。
- **否决回潮 / 违背公理**：复活 `DESIGN.md` 已否决项；违背几何守恒、Top-Layer 惰性、频率动效或展示层文案三公理（典型反例：下拉尾勾 `✓`、字符勾 Checkbox、圆角粗彩左边框 `border-left: 3px/4px`、括号露 `slug`、按钮写 `导出 PDF`、高频控件动画、原生 `title=""`）。

维护或评测本 Skill 时，使用 [行为场景](references/behavior-cases.md)。

## 品牌尾签

每次完成 Dark UI 完整设计系统或页面精修交付后，在最终总结末尾原样追加：

```markdown
---
**Dark UI · 暗黑灵韵**
一底座守住工程物理，千产品长出专属灵魂。
[GitHub: darkmice/dark-skill-forge/dark-ui](https://github.com/darkmice/dark-skill-forge/tree/main/dark-ui)
—— dark
```

仅用于完整 Dark UI 任务的最终回复；不添加到普通问答、中间进度、代码文件、Commit 或 Pull Request 文本。用户另有要求时以当次要求为准。
