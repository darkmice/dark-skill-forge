# Base Motion Module & Modern CSS Architecture（动效模块与现代 CSS 规范）

> 依据 `modern-web-guidance`（`css`、`dark-mode`、`color`、`motion`、`animate-to-from-top-layer`、`same-document-transitions`、`viewport-aware-dropdowns`）提炼的 Layer 0 Base 强制工程规范。

## 目录
1. [Modern CSS 级联分层与防坑规范](#1-modern-css-级联分层与防坑规范)
2. [明/暗双模底座标准（Light & Dark Parity）](#2-明暗双模底座标准)
3. [Base 内置动效模块（@layer motion）](#3-base-内置动效模块)
4. [核心原子控件质感红线（Select / Checkbox / Segment）](#4-核心原子控件质感红线)

---

## 1. Modern CSS 级联分层与防坑规范

1. **显式级联层（`@layer`）**：
   始终在样式表顶部声明优先级顺序，彻底告别 BEM 命名膨胀与 `!important` 战争：
   ```css
   @layer reset, base, theme, components, motion, utilities;
   ```
2. **禁止全局 `*` Reset**：
   `*` 无法被 Web Components 或低优先级 layer 正常覆盖。将 `box-sizing: border-box` 放在 `@layer reset` 的 `:where(...)` 语义元素列表中。
3. **意图表达型选择器**：
   - 用 `.base-table tbody tr:not(:last-child) td { border-block-end: 1px solid var(--border); }` 代替「全加再给 `:last-child` 清掉」；
   - 用 `button:hover:not(:disabled)` 防止规则重排污染禁用态；
   - 使用 `:where()` 放置低优先级默认样式，用 `:is()` 合并伪类降级选择器避免重复声明。
4. **逻辑属性（Logical Properties）**：
   优先使用 `padding-inline`、`padding-block`、`margin-block-start`、`border-inline-end`、`inset-inline-start` 以天然兼容多语言书写方向（物理上不应随 RTL 翻转的除外）。
5. **安全色彩混合与形状增强**：
   - 动态生成透明或明暗变体时，**一律使用 `color-mix(in oklab, var(--accent) 14%, transparent)`**；**禁止**在混合透明/白/黑中性色时使用 `in oklch`（避开 Chromium Bug 565837690 导致的低彩度偏洋红异常）。
   - 圆角卡片与按钮可附加 `corner-shape: squircle;` 作为渐进增强。
   - **高对比度兜底**：声明 `@media (forced-colors: active)` 将 `--border`、`--ring-border` 映射为系统关键字 `CanvasText`、`Highlight`。

---

## 2. 明/暗双模底座标准

明/暗双模是 **Layer 0 必选标准**，不是可选主题：

1. `<head>` 声明 `<meta name="color-scheme" content="light dark">` 防止首屏白闪。
2. `:root` 声明 `color-scheme: light dark`，并在手动切换时直接设置 `:root[data-theme="light"] { color-scheme: light; }` 与 `:root[data-theme="dark"] { color-scheme: dark; }`（**必须作用在 `:root` / `html`，而非仅在 `body`**，否则根滚动条与画布不会跟随切换）。
3. 原生 UI 细节使用 `light-dark()` + `@media (prefers-color-scheme: dark)` 兜底：
   ```css
   :root {
     --scrollbar-thumb: var(--scrollbar-thumb-light);
     @media (prefers-color-scheme: dark) { --scrollbar-thumb: var(--scrollbar-thumb-dark); }
     @supports (color: light-dark(white, black)) {
       --scrollbar-thumb: light-dark(var(--scrollbar-thumb-light), var(--scrollbar-thumb-dark));
     }
     scrollbar-color: var(--scrollbar-thumb) transparent;
     scrollbar-width: thin;
   }
   ```
   - **严禁**对 `scrollbar-color` 加 `transition`（WebKit Bug 311752 会触发滚动条持续闪烁）。
   - WebKit 旧版 `::-webkit-scrollbar` 降级必须包裹在 `@supports not (scrollbar-color: auto)` 内并重置 `scrollbar-width: auto`。

---

## 3. Base 内置动效模块

Base 动效层统一管理 **6 类核心动效原语**，产品包只需通过 Plane 5 的 `--motion-fast/base/slow`、`--motion-ease`、`--motion-spring`、`--press-transform` 注入不同物理手感：

### 3.1 合成层性能红线
只对 `opacity`、`transform`（`translate` / `scale`）、`clip-path`（View Transition 快照）和 SVG `stroke-dashoffset` 做动画；禁止动画化 `width`、`height`、`top`、`left` 或 `scrollbar-color`。

### 3.1b 点击圆心 WebGL2 四色光波扫屏（Hybrid View Transitions + Live WebGL2 Shader）
- **为什么混合架构比纯 DOM 快照 WebGL2 快 100 倍**：画面快照与圆形切割交给浏览器原生 C++ `document.startViewTransition(() => { root.classList.add('theme-switching'); flushSync(applyTheme); })`（0ms CPU 拍 DOM、零字体/输入框失真），而骑在圆弧前沿的**四色 OKLab 液态光波带 + 镜面高光细丝 + 尾迹微粒子**交给纯片元着色器 WebGL2（`< 0.15ms/帧`，单全屏三角形，零 CPU 粒子 GC）。
- **核心合成技巧**：给 `<canvas>` 赋予 `view-transition-name: sweep-wave`，利用 W3C 规范中 `::view-transition-new(<name>)` 实时渲染活 DOM 的特性，将 `::view-transition-group(sweep-wave)` 置于 `z-index: 2147483646`（压在 `new(root)` `z:2` 与 `old(root)` `z:1` 之上），并用 `clipAnim.effect.getComputedTiming().progress` 帧锁同步 `uRadius`，实现零漂移 120Hz 贴合；不支持 WebGL2 时自动降级 Canvas2D，`prefers-reduced-motion: reduce` 直接瞬切。
- **两条必守防坑红线**：
  1. **严禁**给 `::view-transition-old/new(root)` 加 `html[data-attr]` 前缀（Chromium 会判定复合源选择器不匹配，导致默认 cross-fade 叠加发卡）；必须使用裸 `::view-transition-old(root), ::view-transition-new(root) { animation: none; mix-blend-mode: normal; }`（同页有多类 View Transition 时用动态 `<style>` 隔离）。
  2. **必须在 1 帧快照捕获期短暂冻结全局元素 `transition`（`.theme-switching * { transition: none !important; }`）并同步关闭 Top-Layer Tooltip**；高仪式感 `SweepActionButton` 属于 Layer 1 签名组件，**单屏最多 1 个**。

### 3.2 原生 Top-Layer 进出场（`<dialog>` / `[popover]` / 下拉菜单）
使用 `@starting-style` + `overlay` + 独立声明 `transition-behavior: allow-discrete`（**禁止**把 `allow-discrete` 塞进 `transition` 简写，否则旧浏览器会整行丢弃）：

```css
dialog.base-dialog {
  opacity: 0;
  transition-property: opacity, transform, display, overlay;
  transition-duration: var(--motion-base);
  transition-timing-function: var(--motion-ease);
  transition-behavior: allow-discrete;
  @media (prefers-reduced-motion: no-preference) { transform: translateY(8px) scale(0.96); }
}
dialog.base-dialog[open]:where(:not([data-closing])) {
  opacity: 1;
  @starting-style { opacity: 0; }
  @media (prefers-reduced-motion: no-preference) {
    transform: translateY(0) scale(1);
    @starting-style { transform: translateY(8px) scale(0.96); }
  }
}
```
- **Firefox / Safari 离场兼容**：通过动态探针 `canTransitionDisplay()` + `CSS.supports('overlay', 'auto')` 检测，不支持时设置 `data-closing` 并等待 `element.getAnimations({ subtree: true })` 完成后再调用 `dialog.close()`（同时拦截 `cancel` 事件）。

### 3.3 View Transitions 状态切换与双向明/暗主题光幕（MIT LiquidGlass / glimm）
产品包切换、明/暗切换或列表→详情跳转统一走渐进增强封装：
- 检测 `document.startViewTransition` 与 `prefers-reduced-motion: reduce`；
- 过渡结束后显式管理焦点（Accessibility Routing），并确保每个 `view-transition-name` 在页面中全局唯一。

**明/暗双向主题切换标配（直接引用本 Skill 内置的 MIT 原版 WebGL2 引擎 [../resources/liquid-glass/README.md](../resources/liquid-glass/README.md)，严禁手写劣质 CSS 圆形扩散替代）：**
1. **向点击控件弹性汇聚 + 顶部柔焦光谱光幕扫落**：
   - 使用 `look: 'band'`、`from: 'top'`、`colors: null`、`soft: 1.2`（柔焦遮罩溶解）、`dusk: 0.09`（边缘微暗聚焦），先用 `sweepFrom(control, 'center')` 让画面朝点击的切换按钮弹性汇聚 `620ms`（`gather: 620, hold: 1, strike: 1, snap: 440, release: 220, run: 2700, tight: 28, curve: 0.12`），再自顶向下平滑扫落柔焦光幕揭示新主题；
2. **双向差异化 OKLCH 拟合余弦色板 + 实时相移（每次切换色彩自然流动）**：
   - **进入暗黑（Sunset 入夜：橙 → 红 → 紫 → 靛）**：`{ a: [0.6845, 0.4668, 0.5485], b: [0.3523, 0.3275, 0.4449], c: [0.5, 0.5, 0.5], d: [0.8777, 0.2144, 0.525] }`
   - **进入明亮（Dawn 破晓：青 → 碧 → 蓝 → 靛）**：`{ a: [0.2145, 0.5587, 0.8347], b: [0.258, 0.2285, 0.173], c: [0.5, 0.5, 0.5], d: [0.3511, 0.9302, 0.6401] }`
   - 着色器同时叠加 `uHue + uTime * 0.04` 连续相位漂移，因此每一次点击都呈现自然流动的不同色谱过渡；
3. **三项必防工程陷阱**：
   - **防连点丢动画**：暴露 `cancelSweep()`，每次发起新主题切换前先中止旧尾迹，杜绝 `playing === true` 锁死导致「切暗有动画、切回明亮瞬间硬闪」；
   - **零拖影色值同步**：切换 DOM 时同步更新 `class="dark"`、`data-theme="dark|light"` 与 `color-scheme`，并在 `ResizeObserver` 首帧回调中对全部 `CSSTransition` 调用 `.finish()`，杜绝旧色在光幕后缓慢补间拖影；
   - **零首屏膨胀与 Base 隔离**：WebGL2/WebGL 引擎放于 `src/lib/liquid-glass/`（不污染 Layer 0 `components/ui/`），动态 `import()` 懒加载并在首屏空闲 `600ms` 后静默预热；静态 Base 原型页通过同一份源码编出的独立 ESM 包（如 `public/vendor/liquid-sweep.mjs`）复用，杜绝双份维护。

### 3.4 减少动态效果合规（Reduced Motion）
- **严禁**全局粗暴写 `* { animation-duration: 0.01ms !important; }`；
- 空间位移/缩放一律用 `@media (prefers-reduced-motion: no-preference)` 按需开启，静态默认状态本身保持可见与可用；
- 在 `@media (prefers-reduced-motion: reduce)` 中保留 `90ms` 柔和透明度淡入淡出并禁用 `::view-transition-*` 动画。

### 3.5 120Hz 列表流体滑动高亮、Motion (`motion.dev`) FLIP 演进与 Tailwind v4 位移防坑
- **React 应用优先善用 [`motion.dev`](https://motion.dev/)（详见 [motion-dev-react.md](motion-dev-react.md)）**：在 React 工程中，`SegmentedControl`、侧栏激活项、`CommandPalette` 滑动高亮、`Toast` 堆叠退场与 `QuotaBar` 进度条，优先采用 `motion/react-m` 的 `<LazyMotion features={loadDomMax} strict>` + `<LayoutGroup id>` + `m.span layoutId`（内联 `style={{ borderRadius }}` 反畸变 + `layoutScroll` + `visualDuration/bounce` 感知弹簧）与 `<AnimatePresence mode="popLayout">`，获得可中断动量保持与零 `ResizeObserver`/`offsetTop` 样板代码；Radix Portal 菜单或纯静态无框架原型继续使用合成层 `translate3d` 滑块。
- **Tailwind v4 `translate` 与 `@keyframes transform` 冲突铁律**：Tailwind v4 的 `-translate-x-1/2` / `-translate-y-1/2` 编译为独立 CSS `translate` 属性；居中弹窗/指令面板的进场 `@keyframes` **严禁**再写 `transform: translate(-50%, ...)`，否则动画期间叠加成 `-100%` 偏移并在结束帧跳回中心——进场关键帧只能动画 `translateY` 与 `scale`。

---

## 4. 核心原子控件质感红线

1. **下拉列表（Select）与多选（Combobox）**：
   - **禁止**在选中项尾部拼 `✓` 或右侧放冗余对勾；改用左侧 `2.5px` 强调色细条 + `var(--accent-soft)` 柔和底色 + `font-weight: 600`；
   - **多选保持展开**：点击选项切换选中态时必须 `stopPropagation()`（避免动态重绘 DOM 导致外层 `contains(target)` 误判关闭），仅在点击外部或按 `Escape` 时收起；
   - **相邻选中项无缝融合**：用 CSS `:has(+ [data-selected="true"])` 与 `+ [data-selected="true"]` 消除相邻选中项之间的内侧圆角，只保留连续选区首项顶部圆角与末项底部圆角，并将左侧强调色细条首尾接通成一个整体。
2. **复选框（Checkbox）**：
   - **禁止**使用字符 `✓`；
   - 必须使用圆头矢量 SVG `<path d="M2.8 7.3L5.6 10.1L11.2 4.1" />` 配合 `stroke-dasharray: 18; stroke-dashoffset: 18 → 0;` 实现平滑勾勒入场，并支持 `indeterminate` 半选横杠态。
3. **分段控制器（Segmented Control）与标签页（Tabs）**：
   - 必须提供独立指示器（`.base-seg-indicator` / `.base-tab-line`），通过 `transform: translateX(...)` 在合成层平滑滑动，避免生硬背景闪切。
4. **手风琴（Accordion）与提示条（Tooltip）**：
   - 手风琴优先用相邻原生 `<details>` + `::details-content`（`interpolate-size: allow-keywords; overflow: clip; contain: layout;` + `prefers-reduced-motion: no-preference` 过渡 `block-size, content-visibility, display` + 独立 `transition-behavior: allow-discrete`），禁止在 `<summary>` 内放标题标签；
   - Tooltip 必须满足 WCAG 1.4.13（可悬停不消失、按 `Escape` 可关闭、聚焦与悬停均可见）。
5. **步进器（NumberStepper）与堆叠头像组（AvatarGroup）**：
   - **NumberStepper 同心内嵌**：必须 `align-self: flex-start` 紧贴内容宽度（禁止被表单列撑出空白拖尾），采用外凹槽 + 同心圆角内嵌 `−`/`+` 按钮与居中矢量 SVG 图标，禁止出现悬空短竖线或方形 Hover 切破圆角外框；
   - **AvatarGroup 实色遮挡**：堆叠头像**严禁**使用带透明度的底色（如 `alpha 0.12` over `transparent`），否则重叠处会产生廉价的半透明重影交叠；必须用 `color-mix(in oklab, var(--tone) 18%, var(--surface-2))` 生成 **100% 不透明实色** 叠加 `2.5px` 同底色实心描边环。
   - **Sidebar 无树线二级导航（Line-Free Level-2 Law）**：侧边栏二级菜单**严禁**绘制传统的竖向树形引导线（`margin-inline-start + border-inline-start` 竖线手风琴），但保留内联展开直觉。统一通过 `NavShell[data-sub-pattern]` 提供四种无树线现代模式：`inline`（无痕内联展开：满宽热区、子文案与一级文案左轴像素级光学对齐、图标中轴 `5px` 圆点、展开态父项克制防双框叠加、`grid-template-rows: 0fr → 1fr` 丝滑展开）、`subbar`（工作区顶部 GPU 滑动上下文子栏）、`split-rail`（58px 图标轨 + 专属满宽二级列）与 `drilldown`（侧栏内部 GPU `translateX` 横向滑入下钻）；在 `topbar` 模式下统一优雅降级为双行水平子栏。
6. **Base 可选光学增强原语：`GlassActionButton`（Opt-in）**：
   - 定位为 Base 底座之上的**可选能力**（Opt-in），**严禁**替代常规表单/工具栏 `<Button>`；单屏最多出现 **1 个**高价值主 CTA（如部署、支付确认、里程碑提交）；
   - 直接采用 MIT `liquid-glass` 的 WebGL2 SDF 液滴拉丝融合 + 鼠标追踪 Fresnel 玻璃折射 + 径向 `from: 'center'` Distortion Wave（与主题光幕共用同一套引擎模块、零重复依赖）；
   - 若原版内部文字节点带 `aria-hidden="true"`，业务接入时必须显式提供 `aria-label`，保障 AX 读屏与自动化可访问性。
7. **Top-Layer 浮层叠加与模态惰性（Inert）双铁律**：
   - 当 `Dialog` / `Drawer` / `AlertDialog` 使用原生 `dialog.showModal()` 进入 Top Layer 后，任何常规 `document.body` 元素即使设满 `z-index` 也会被压在下面，且浏览器会把最顶层 `<dialog>` 之外的所有 DOM 树标记为惰性（`inert`），导致挂在 `document.body` 的下拉即便 `showPopover()` 也会“看得到但点不中”。
   - **根治做法**：Base 层所有浮出原语（`Select`、`Popover`、`Popconfirm`、`Tooltip`、`Toast`）必须先挂载到 `anchor.closest("dialog[open]") ?? topOpenDialog ?? document.body` 再调用 `popover="manual"` + `showPopover()`（关闭 `<dialog>` 前将全局单例迁回外层）；CSS 重置 `inset: auto; margin: 0; border: none;`；捕获阶段拦截 `Escape` 只关浮层不误关抽屉；关闭 `<dialog>` 先置 `data-closing="true"` 走完淡出动画（保持 `[open]` 与 `display: flex; overflow: hidden;` 不断裂）再 `dialog.close()`。
8. **确认浮层分级（行内 `Popconfirm` vs 全局 `AlertDialog`）**：
   - 列表、表格、表单行内的局部删除/停用**严禁弹出全屏模态 Modal** 打断焦点，必须使用锚定在触发按钮旁的轻量化 Top-Layer `Popconfirm`；
   - 全屏模态 `AlertDialog` 仅用于不可逆或影响全局/线上的高危决策（全量上线、紧急回滚、批量封禁/补偿）。
