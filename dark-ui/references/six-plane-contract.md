# Six-Plane Theme Pack Contract（六维正交扩展契约）

> 目标：让同一套 `Layer 0 Base Kernel` 在零修改组件 DOM 与业务逻辑的前提下，通过声明式 `Theme Pack` 扩展出截然不同的产品骨相。

## 目录
1. [Layer 0 底座标准动态轴（所有产品共享）](#1-layer-0-底座标准动态轴)
2. [Layer 1 六维扩展插槽规范](#2-layer-1-六维扩展插槽规范)
3. [推荐代码目录与隔离结构](#3-推荐代码目录与隔离结构)
4. [常见 CSS 变量陷阱](#4-常见-css-变量陷阱)

---

## 1. Layer 0 底座标准动态轴

在 `:root` 中定义且允许运行时动态调节（滑块 / 偏好设置 / 主题包默认值）：

```css
:root {
  /* 3 条正交动态轴 */
  --radius: 8px;     /* 0px (瑞士建筑) ~ 18px (柔和消费/液态玻璃) */
  --scale: 1;        /* 0.88 (高密专业) ~ 1.12 (舒适大字) */
  --density: 1;      /* 0.78 (紧凑操盘) ~ 1.30 (画廊舒展) */

  /* 严格同心圆角几何守恒 */
  --r-stage: calc(var(--radius) * 1.65);
  --r-card: calc(var(--radius) * 1.35);
  --r-panel: calc(var(--radius) * 1.10);
  --r-control: var(--radius);
  --r-sm: calc(var(--radius) * 0.72);
  --r-xs: calc(var(--radius) * 0.48);
  --r-pill: 9999px;

  /* 尺寸阶梯与排版韵律 */
  --text-xs: calc(11px * var(--scale));
  --text-sm: calc(12px * var(--scale));
  --text-base: calc(13px * var(--scale));
  --text-md: calc(14.5px * var(--scale));
  --text-lg: calc(17px * var(--scale));
  --text-xl: calc(22px * var(--scale));
  --text-hero: calc(44px * var(--scale));

  --h-xs: calc(26px * var(--scale));
  --h-sm: calc(33px * var(--scale));
  --h-md: calc(40px * var(--scale));
  --h-lg: calc(46px * var(--scale));

  --sp-1: calc(4px * var(--density));
  --sp-2: calc(8px * var(--density));
  --sp-3: calc(12px * var(--density));
  --sp-4: calc(16px * var(--density));
  --sp-5: calc(22px * var(--density));
  --sp-6: calc(28px * var(--density));
  --row-h: calc(46px * var(--density));
  --cell-px: calc(13px * var(--density));
  --leading-body: calc(1.38 + (var(--density) - 0.75) * 0.34);
}
```

---

## 2. Layer 1 六维扩展插槽规范

每个产品主题包 `[data-product="<id>"][data-theme="light|dark"]` 必须完整声明以下 6 个平面，缺一不可：

### Plane 1 — Color & Contrast (`Radix 12-Step OKLCH + APCA`)
- **禁止手拍暗黑明度**：暗黑模式必须采用 **Radix Colors 12 阶感知明度曲线（`--n-1` ~ `--n-12`）+ APCA（WCAG 3.0 `Lc`）防眩光舒适带**，消除纯黑底配纯白字/纯白按钮的视网膜光晕刺眼问题（Halation Effect）：
  - **Dark 12 阶标准明度阶梯（OKLCH `L`）**：
    - `Step 1`（`--bg` 画布）：`0.168–0.185`（严禁 `< 0.155` 的死黑悬崖）
    - `Step 2–4`（侧栏 / 卡片 / 浮层）：`0.195 → 0.222 → 0.250`（相邻层级平滑 `ΔL ≈ 0.022–0.028`）
    - `Step 5–8`（交互底 / 边框）：`0.275 → 0.308 → 0.320 → 0.380`
    - `Step 10–12`（弱墨 / 次墨 / 主墨）：`0.635 → 0.742 → 0.884`（主墨严禁 `> 0.920` 纯白刺眼）
  - **暗黑主按钮防大灯效应**：`--primary` 明度控制在 `0.855–0.870`（柔雾钛银白），比 `#ffffff` 降低 ~35% 刺眼度同时保持按钮文字 ≥ 9:1 清晰对比；
  - **暗黑语义色克制彩度**：暗模式下语义色与强调色 OKLCH Chroma 收敛至 `0.130–0.165`，禁止高饱和霓虹刺眼；
  - **双数学门禁与命令行生成**：正文对比度同时满足 **WCAG 2.1 ≥ `4.5:1`** 与 **APCA `|Lc| ∈ [68, 92]`**（由 `audit_base_isolation.mjs` 门禁 `G7` 自动校验）。新产品开包时优先运行生成器产出标准 12 阶双模色板，再微调语义强调色：
    ```bash
    node <skill-dir>/scripts/generate_12step_palette.mjs --product <id> --hue 256 --chroma 0.006 --accent-hue 256
    ```
- 语义槽位：`--n-1..--n-12`、`--bg`、`--surface-1`、`--surface-2`、`--popover`、`--fill`、`--fill-hover`、`--row-hover`、`--ink`、`--ink-muted`、`--ink-subtle`、`--border`、`--border-strong`、`--ring-border`、`--ring-halo`、`--primary` / `--primary-ink`、`--accent` / `--accent-soft` / `--accent-ink`、`--ok` / `--warn` / `--danger` / `--info`（各自带 `-bg` 与 `-stroke`）。

### Plane 2 — Surface & Material（表面物理）
- `--canvas-bg-image` / `--canvas-bg-size`（如点阵微网格、双极光柔和衰减、纯纸面 `none`）
- `--specular-line`（卡片顶部 `1px` 镜面折射线；无卡片流派设为 `none`）
- `--input-well-shadow`（内凹槽投影；极简平面流派设为 `none`）
- `--card-blur`（玻璃流派设为 `20px–28px`，其余设为 `0px`）

### Plane 3 — Typography Voice（字体人格）
- `--font-display`（展示大标题，如衬线编辑体 vs 几何无衬线）
- `--font-sans`（正文与控件）
- `--font-mono`（代码、IP、金额、索引号，必须配 `font-variant-numeric: tabular-nums`）
- `--display-weight` / `--display-tracking`（例如金融巨型数字 `-0.045em`，编辑衬线 `-0.02em`）

### Plane 4 — Chrome & Elevation（容器语法与高度）
- `--shadow-card`（立体流派用多层柔影 + 顶光内描边；瑞士建筑流派强制 `0 0 0 1px var(--border)` 零阴影）
- `--shadow-control` / `--shadow-popover` / `--btn-primary-shadow`
- 决定页面外壳是「悬浮三栏」「零卡片分割线」还是「双栏执行座舱」。

### Plane 5 — Motion & Tactility（动效物理）
- `--motion-ease`（硬核工具 `cubic-bezier(0.2, 0.8, 0.2, 1)` / 编辑画册 `cubic-bezier(0.22, 1, 0.36, 1)` / 消费金融弹簧 `cubic-bezier(0.34, 1.4, 0.64, 1)`）
- `--motion-ms`（`110ms–200ms`）
- `--press-transform`（按压物理反馈，如 `translateY(1px) scale(0.985)` 或 `scale(0.965)`）

### Plane 6 — Control & Data Recipes（控件形态覆写）
- `--btn-radius-override`（默认继承 `var(--r-control)`；雕塑胶囊流派可覆写为 `9999px`）
- `--badge-radius-override`（胶囊 `9999px` vs 硬件铭牌 `var(--r-sm)` vs 建筑签章 `0px`）

---

## 3. 推荐代码目录与隔离结构

在 React / TanStack Start / Tailwind v4 工程中强制如下边界：

```text
src/
├── base/                         # LAYER 0: 零产品偏见，可直接抽成独立 npm 包
│   ├── tokens/base-axes.css      # 3 条动态轴 + 同心圆角公式 + 6 维契约槽位
│   ├── primitives/               # Button, Input, Select, Switch, Dialog, Toast (Radix)
│   └── data/DataTable.tsx        # TanStack Table v8 通用内核
├── themes/                       # LAYER 1A: 可插拔产品风格包（只写声明式 CSS/Token）
│   ├── aipod/pack.css            # AI 路由控制塔 6 维契约
│   ├── monograph/pack.css        # 瑞士编辑台 6 维契约
│   └── pulse/pack.css            # 金融执行终端 6 维契约
└── features/<product>/           # LAYER 1B: 产品专属特征组件（Signature Widgets）
    └── widgets/                  # 如 RoutePatchLink.tsx / TactileCloseSlider.tsx
```

**依赖方向铁律**：`features/*` → `base/*`（单向）；`base/*` **严禁** import `themes/*` 或 `features/*`。

---

## 4. 常见 CSS 变量陷阱

1. **`:root` 延迟引用陷阱**：不要在 `:root` 中写 `--input-well: inset 0 1px 2px rgba(0,0,0,0.06), inset 0 0 0 1px var(--border-strong);`——如果 `--border-strong` 只在子属性 `[data-product][data-theme]` 中定义，`:root` 阶段该变量会求值为 guaranteed-invalid，导致整条阴影失效。正确做法是将独立阴影设为 `--input-well-shadow`，在组件类上组合：`box-shadow: inset 0 0 0 1px var(--border-strong), var(--input-well-shadow);`。
2. **原生聚焦轮廓污染**：自定义卡片按钮（如侧栏切换卡）必须声明 `:focus { outline: none; }` 与 `:focus-visible` 走统一的 `--ring-border` + `--ring-halo`，避免点击后出现浏览器默认黄/蓝粗框。
