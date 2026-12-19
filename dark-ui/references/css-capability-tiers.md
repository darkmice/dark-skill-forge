# CSS Capability Tiering Protocol（2026 四阶能力分级与反例拦截库）

> 目的：拒绝把 60+ 条零散 CSS 技巧直接堆进 `SKILL.md` 造成 Token 稀释与实验特性污染。所有现代 CSS 能力按 **「渲染管线收益 × 跨引擎退化安全性」** 严格分入四阶，服从以下 5 条形式化不变量：
> - **I1（零主线程下沉）**：能交给浏览器 C++ 布局/合成器线程的能力（滚动边缘渐隐、防滚链、`@container`、`:has()`、Top-Layer），严禁写 JS `scroll`/`resize` 轮询。
> - **I2（单调渐进增强）**：非全引擎 Baseline 的特性只能做「体验增益」，绝不能成为可见性/可用性前置条件。
> - **I3（零布局抖动 CLS=0）**：任何 hover/active/open/scroll 切换不得引发相邻元素几何位移。
> - **I4（色彩空间防污染）**：凡涉及 `transparent` / 白 / 黑的 `color-mix()`，强制 `in oklab`（严禁 `in oklch` 避开 Chromium Bug 565837690）。
> - **I5（门禁高于散文）**：能用 `@supports` / TypeScript / `audit-ui` 机器裁决的，不靠口头提醒。

---

## Tier 0 — 全引擎生产必选基线（Layer 0 Base 强制标配）

零副作用、全引擎稳定，所有基于 Base 的产品必须默认开启：

| 能力 | 核心写法 | 根治的系统级痛点 |
|---|---|---|
| **滚动条防整页抖动** | `html { scrollbar-gutter: stable; }` | 弹窗打开或列表增删导致滚动条出现/消失时，消灭 `15px` 横向跳动 |
| **防滚动链穿透** | `dialog, .drawer, aside { overscroll-behavior: contain; }` + `dialog::backdrop { overscroll-behavior: contain; }` | 弹窗/侧栏滚到底部时，绝不连带滚动底层页面 |
| **层叠上下文隔离** | `.card, .panel { isolation: isolate; }` | 封死卡片内部 `z-index`，角标/悬浮态绝不穿透吸顶栏 |
| **排版微建筑默认** | `h1, h2, h3 { text-wrap: balance; }` / `p { text-wrap: pretty; }` / `font-variant-numeric: tabular-nums` | 消灭标题孤字、正文孤行与数字跳动 |
| **Flex/Grid 缩窄防撑破** | `min-width: 0; overflow-wrap: anywhere;` | 消灭长英文/Token 撑破卡片与省略号失效 |
| **自适应无媒体查询网格** | `grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr))` + `subgrid` | 窄屏零溢出、嵌套卡片子项严格跨列对齐 |
| **动态视口与吸顶偏移** | `100dvh`、`scroll-margin-top`、逻辑属性（`padding-inline`/`inset-inline-start`） | 兼容移动端动态地址栏、锚点跳转不被顶栏遮挡、天然支持 RTL |
| **父态派生与过滤斑马纹** | `:has(...)`、`:nth-child(even of :not([hidden]))` | 零 JS 派生相邻连片/父级状态；过滤行后斑马纹依然精准 |
| **防字重切换抖动** | 横排导航/Tab 保持等宽占位（`inline-grid` + `::after { content: attr(data-label); font-weight: 600; visibility: hidden; height: 0; }`）或固定字重 | 消除 `500 → 600` 切换导致的相邻项像素级微颤 |

---

## Tier 1 — 零 JS 合成器渐进增强（`@supports` 包裹，120Hz 零主线程开销）

现代 Chromium/WebKit 直接享受零 JS 性能跃升，旧浏览器静默退化且零功能损伤：

1. **滚动列表动态边缘渐隐（替代 JS `onScroll` 阴影监听）**：
   ```css
   @property --scroll-fade-top { syntax: "<length>"; inherits: false; initial-value: 0px; }
   @property --scroll-fade-bottom { syntax: "<length>"; inherits: false; initial-value: 0px; }
   @supports (animation-timeline: scroll()) {
     .base-scroll-fade {
       mask-image: linear-gradient(to bottom, transparent, oklch(0 0 0) var(--scroll-fade-top), oklch(0 0 0) calc(100% - var(--scroll-fade-bottom)), transparent);
       animation: scroll-fade-edges linear both;
       animation-timeline: scroll(self);
     }
     @keyframes scroll-fade-edges {
       0% { --scroll-fade-top: 0px; --scroll-fade-bottom: 18px; }
       8% { --scroll-fade-top: 14px; --scroll-fade-bottom: 18px; }
       92% { --scroll-fade-top: 14px; --scroll-fade-bottom: 18px; }
       100% { --scroll-fade-top: 14px; --scroll-fade-bottom: 0px; }
     }
   }
   ```
2. **单轴滚动不破坏外层 Sticky**：`@supports (overflow: clip)` 下对横向滚动表格容器使用 `overflow-x: auto; overflow-y: clip;`，确保外层吸顶表头/工具栏继续吸附。
3. **多行弹性胶囊均匀分布**：工具栏/筛选胶囊组加 `flex-wrap: balance;`（支持的引擎自动均衡每行元素数量，不留难看的单颗孤岛）。
4. **容器首尾边距自动修剪**：卡片/弹窗内容容器加 `margin-trim: block;`，自动裁掉首尾子元素触边 margin。
5. **滚向感知吸顶栏**：`@supports (container-type: scroll-state)` 下用 `@container scroll-state(scrolled: ...)` 纯 CSS 响应滚动方向，零 `window.scroll` 事件。
6. **子树级视图过渡**：`element.startViewTransition()` + `view-transition-scope: all`，局部切换面板不冻结整页交互。
7. **`light-dark()` 图像/渐变双模**：支持后可直接用 `light-dark(url(...), url(...))` 减少双模重复声明。

---

## Tier 2 — 新一代声明式交互（原生优先 + JS 自动回退）

逐步取代笨重 JS 状态机，但当前阶段必须附带兜底路径：

- **`[focusgroup]`**：声明式 Roving Tabindex 键盘方向键游走，未来替代手写 `attachRovingGroup()`。
- **Scoped CSS Anchor Positioning（`anchor-scope` + `anchor-name` + `@position-try` + transform 跟随）**：重复列表项复用同名锚点，破出 `overflow: hidden` 且零 `z-index` 战争（旧引擎由 Portal + `getBoundingClientRect()` 自动回退）。
- **`timeline-trigger` / `animation-trigger`**：声明式滚动触发进出场动效，替代 `IntersectionObserver`。
- **`@supports at-rule(@...)` / `named-feature(...)`、`alpha(from <color> / ...)`、`revert-rule`**：更精准的特性探测与局部级联回退。

---

## Tier 3 — 明确拦截与反例库（严禁作为 Base 必选依赖）

以下特性**禁止直接写入 Layer 0 Base 核心路径**（每条均附真实工程反例）：

| 被拦截项 | 拦截原因（形式化反例） | 正确替代方案 |
|---|---|---|
| `color-mix(in oklch, ... transparent/white/black)` | **违背 I4**：Chromium Bug 565837690 导致低彩度中性色混入透明/白/黑时产生明显粉红/紫偏色 | 统一使用 **`color-mix(in oklab, ...)`** |
| `contrast-color()` | **违背 G7（APCA 防眩光）且跨引擎未全量**：仅返回硬纯黑 `#000` / 纯白 `#fff`（`|Lc| > 105`），在暗黑模式制造刺眼光晕 | **Baseline Relative Color 自动反色公式**：`oklch(from var(--primary) clamp(0.165, (0.64 - l) * 999, 0.985) 0.008 h)` —— 无需手写 `--primary-ink` / `--accent-ink`，全引擎支持且把明度锁在 APCA 舒适带并继承同色相微彩度；Hover 同理可用 `oklch(from var(--primary) calc(l + clamp(-0.055, (0.55 - l) * 999, 0.065)) c h)` 自动派生 |
| `appearance: base-select` 替换 Headless Select | **违背 I2 + G1**：跨引擎尚未全量落地，在 Safari/Firefox 会立刻退化回原生丑 `<select>` | 保持 **Headless Custom Select / Radix Select**，待 Baseline Widely Available 再切 |
| `border-shape`、`random()`、`if(style())`、`HTML-in-Canvas`、`Out-of-order Streaming`、`OpaqueRange` | **违背 I2**：属于 2026 实验/单引擎前沿 API，用于底座会直接破坏非 Chromium 浏览器可用性 | 仅可用于个人实验 Demo 或带严格 `@supports` 的纯装饰彩蛋，严禁进 Base |
