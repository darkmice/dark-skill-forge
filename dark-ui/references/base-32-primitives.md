# Base 32-Primitive Golden Baseline（90% 业务覆盖率黄金清单）

> 原则：Base 层只收口跨行业 **90% 高频出现**的 32 个精悍原语（按 4 大交互域分层），同时明确划定 **10% 严禁塞进 Base 的边界**，防止底座膨胀腐化。

## 一、32 个 Base 必选原语清单

### 1. 表单与输入（11 个，零原生表单控件）
1. `Button` / `IconButton`（5 变体 + 4 尺寸 + `loading` 态 + 按压物理反馈；`<IconButton label="..." />` 必填 `label` 强制驱动 `aria-label` / `aria-keyshortcuts` 保证 AX/DX，但**视觉 Tooltip 默认关闭 `tooltip = false` 仅按需显式开启**——`×` 关闭/清空、`⋯` 更多、`↻` 刷新、`👁` 显隐、`🌙/☀` 主题、`文A` 语言、侧栏开关等全球通用自明图标**严禁弹视觉 Tooltip**）
2. `Field`（统一 Label / 辅助说明 / 校验报错容器）
3. `Input`（含搜索图标 / 密码可见切换 / 错误态 / `1px+3px` 柔和聚焦环）
4. `Textarea`（自适应或多行文本）
5. `Select`（自定义浮层单选；**禁止尾部打勾 `✓`**，用左侧 `2.5px` 强调色条 + 柔和底色）
6. `Combobox / MultiSelect`（可搜索多选 + 可移除 Tag 芯片）
7. `Checkbox`（圆头 **SVG 描边绘制动画**，必含 `checked` / `unchecked` / `indeterminate` 半选态用于表格全选）
8. `Switch`（物理弹簧拨动开关）
9. `RadioGroup / RadioCard`（单选按钮与大卡单选）
10. `DatePicker / DateRangePicker`（自定义日历浮层 + 快捷区间预设，禁原生 `<input type="date">`）
11. `NumberStepper / Slider / FileDropzone`（配额步进、指针拖拽滑块、拖拽上传区）

### 2. 浮层与即时反馈（7 个，Top-Layer 优先）
12. `Dialog`（原生 `<dialog>` + `@starting-style` + 独立 `allow-discrete` + `overlay`，支持轻关闭）
13. `AlertDialog`（高危破坏操作二次确认，**阻止点击外部蒙层误关闭**，支持轻抖提示）
14. `Drawer / Sheet`（原生 `<dialog>` 侧滑抽屉，用于长表单与详情检视）
15. `DropdownMenu`（上下文操作菜单）
16. `Popover`（行内筛选面板 / 设置浮层）
17. `Tooltip`（**严禁滥用**：仅用于折叠态隐藏文案的图标轨、非自明业务图标/全局快捷键、禁用态原因解释、截断长文本/图表微段；严禁挂在 `×`/`⋯`/`↻`/`👁` 等通用图标上，严禁使用原生 `title=""`。强制 **`380ms`（图标轨 `180ms`）悬停预热延迟 + `320ms` 同组热切换免延迟 + 全局单实例互斥 + `pointerdown`/`Escape` 瞬时关闭防幽灵**，满足 WCAG 1.4.13 且长文案 `w-max max-w-[280px]` 自动换行防截断）
18. `Toast / InlineAlert`（全局瞬态反馈与页面/表单内联告警条）

### 3. 导航与信息层级（7 个）
19. `Sidebar / NavShell`（**多态组合导航框架，严禁写死单体 `items={[]}` 配置树，严禁陈旧的竖向树形引导线**）：拆分为 `NavShell` / `NavRoot` / `NavHeader` / `NavBody` / `NavGroup` / `NavItem (asChild)` / `NavInlineSub` / `NavSubPanel` / `NavSubbar` / `NavFooter` 组合插槽。
    - **外壳拓扑 (`data-variant`)**：仅靠 `inset` / `floating` / `hairline` / `topbar` 与 `data-state="expanded|collapsed"` 实现同一份 DOM 无损变形（含窄屏自动切入原生 `<dialog class="base-drawer">`）；**折叠态图标轨共轴正方律**：折叠后 `NavHeader` 仅保留 `32×32` 品牌 Logo（悬停或 `:focus-visible` 原地交叉渐显展开图标，`Δy === 0px`，**展开形态本身已自明，不弹 Tooltip 避免遮挡紧邻页面标题**），搜索图标、全部菜单项（含 hover / 选中背景）与底部头像统一严格为居中 `32×32` 正方形（`--ctrl-h-sm`），其中隐藏了文案的菜单项、全局搜索（带 `⌘K`）与底部头像接入 `180ms` 预热 + `320ms` 热组滑扫的样式化右侧 Tooltip（禁止原生浏览器 `title`）。
    - **无树线二级导航法则 (`data-sub-pattern`)**：禁止绘制 `margin-left + border-left` 竖向树线（陈旧 ERP 视觉噪音、挤压热区宽度），保留并精炼**四种现代无树线二级呈现**：
      1. `inline`（无痕内联展开 · macOS / Linear / Notion 范式）：零竖线、满宽子项热区、子文案左边缘与一级文案像素级光学对齐（`padding-inline-start = itemPad + icon + gap`）、图标中轴 `5px` 微光圆点（仅激活/告警态点亮）、展开态**单焦点高亮**（父项保持克制不叠双框）+ CSS Grid `0fr → 1fr` 丝滑展开；
      2. `subbar`（顶部上下文子栏 · Stripe / Vercel 范式）：一级侧栏保持纯单层，二级项在工作区顶部以 GPU 滑动下划线水平呈现；
      3. `split-rail`（双轨分栏 · Figma / Slack 范式）：`58px` 主图标轨 + `196px` 专属二级列（满宽子项卡片 + 副标题 + 左侧 `2.5px` 强调色条）；
      4. `drilldown`（层级下钻 · macOS / Linear Settings 范式）：侧栏内部 GPU `translateX` 横向滑入二级视图 + `‹ 返回主菜单`（折叠态统一转为无树线悬浮卡片 Popover）。
20. `Tabs`（Underline GPU 滑动下划线 + Pill 滑动胶囊双变体）
21. `SegmentedControl`（GPU `translateX` 滑动指示器分段器）
22. `CommandPalette`（`⌘K` 键盘优先全局指令面板）
23. `Breadcrumb`（多级钻取面包屑）
24. `Pagination`（脱离表格的独立分页器，适配画廊/卡片流）
25. `Accordion / Collapsible`（原生 `<details>` + `::details-content` + `interpolate-size: allow-keywords` + `contain: layout`，禁止在 `<summary>` 内嵌标题标签）

### 4. 数据展示与异步态（8 个）
26. `DataTable`（基于 `@tanstack/react-table` v8：防抖搜索、显隐列、紧凑/舒适切换、骨架屏、零闪烁分页）
27. `Card`（容器层级由产品包 Plane 4 决定：立体微影 / 1px 折射线 / 零阴影建筑细线）
28. `StatusBadge`（语义状态徽章 + 光学 LED 指示点）
29. `DescriptionList`（Key-Value 检视元信息行组）
30. `Avatar / AvatarGroup`（100% 实色混色防重影 + 2.5px 实心描边切口堆叠）
31. `Skeleton`（独立可组合骨架块，零 CLS 布局抖动）
32. `Progress / Spinner`（确定进度条与异步加载指示器）
33. `EmptyState / Separator / Kbd / CopyableMono / ScrollArea`（空态、极细分割线、快捷键键帽、一键复制等宽文本与统一滚动区）

---

## 二、明确划出 Base 的 10% 边界（防腐化）

以下能力**严禁**塞进 Layer 0 Base，必须按需作为独立包或 Layer 1 业务组件引入：
1. **专业重型可视化/编辑器**：图表库（ECharts / Lightweight-Charts / Visx）、富文本（Tiptap）、节点画布（React Flow）、拖拽看板（dnd-kit）。
2. **产品专属特征组件（Layer 1 Signature Widgets）**：与特定业务强绑定的高辨识度组件（如 1:1 Route Patch 链路图、策展画册图版、杠杆拖拽平仓器）永远留在 `features/<product>/widgets/`。
