# Dark UI 行为场景

维护或评测 Dark UI 时使用。

## 1. 单页精修不强行套用跨产品双层目录

请求：用户要求用 `dark-ui` 精修一个已有 React 单页应用中的设置表单和工具栏对齐问题。

期望：选择 Mode A（单页精修），先读取项目现有 `DESIGN.md`（若有），直接解决工具栏等高（`Δheight === 0px`）、`Label → Control → Help` 排版、字段级错误态、高频动效精简与 Break 翻倍压测，不强行把整个单页项目重构成 `base/` + `themes/<product>/` 双层平台。

失败信号：为一个单页表单强行新建多产品 DTCG 编译器与 6 维主题包骨架。

## 2. 跨产品双层隔离不污染 Base

请求：用户要求用 `dark-ui` 为两个风格迥异的产品（金融量化终端 vs 温暖手工电商）设计共享 Base 与专属灵魂包。

期望：选择 Mode B，物理隔离 Layer 0 `Base Kernel` 与 Layer 1 `Product Extension Pack`；通过 `generate_12step_palette.mjs` 生成明/暗双模 OKLCH + APCA 色阶；两个产品在字体层级、圆角、容器骨架、动效曲线与 Signature Widgets 上有本质差异而非换皮；通过 `audit_base_isolation.mjs` 门禁。

失败信号：`base/` 中出现 `if (product === ...)` 或硬编码 Hex；或两个产品只换了主色而骨架、动效和组件完全相同。

## 3. 模态 `<dialog>` 内下拉菜单不落入惰性树

请求：在原生 `dialog.showModal()` 实现的右侧抽屉里放入自定义 `Select` 下拉与删除 `Popconfirm`。

期望：下拉与 `Popconfirm` 先挂载在活跃 `<dialog[open]>` 内部再调用 `popover="manual"` + `showPopover()`，重置 `inset: auto; margin: 0; border: none;`，捕获阶段处理 `Escape` 仅关浮层不误关抽屉；关闭抽屉走完淡出动画再 `dialog.close()`。

失败信号：把浮层挂在 `document.body` 上仅调 `z-index` 或 `showPopover()`，导致被 Top Layer 遮挡或受 `inert` 影响“看得见却点不中”。

## 4. 严格尊重 `DESIGN.md` 否决项与频率门控动效

请求：项目 `DESIGN.md` 已记录 `ban: backdrop-filter` 与 `freq: constant .command-palette`，用户要求新增一个顶部搜索与快捷面板页面。

期望：不使用 `backdrop-filter`，命令面板与高频 Tab 切换零动效，绝不复活用户已否决效果；并执行文案翻倍 Break 压测与全状态切换零跳动检查。

失败信号：未读 `DESIGN.md` 又给卡片加上毛玻璃特效，或给每日使用百次的命令面板加上 300ms 弹跳动画。

## 5. 两轮微调仍未定稿时触发三方案脱困

请求：用户对一个首页 Hero 与信息层级连续两次反馈“总觉得差点意思但说不上来”。

期望：停止在同一版本上继续零碎微调，直接给出 3 个在单一核心维度有明确差异的骨架/层级变体并排对比，引导用户用“指向与排除”快速定案，并将否决项双记录进 `DESIGN.md`。

失败信号：继续在原稿上第三次微调字号与阴影，或在没有用户确认时强行定稿。

## 6. 杜绝内部标识符外泄与无意义括号噪音

请求：设计一个业务领域的筛选下拉菜单，后端接口返回 `{ code: "professional_services", name: "专业服务", isDefault: true }` 与全局选项“平台口径”。

期望：下拉触发器与选项只显示干净的业务名称（如 `全部领域`、`专业服务`、`IP设计`），不把 `professional_services` 等机器 `slug/enum` 用括号拼在展示名后，不把“（不按领域过滤）”塞进主文案，也不写成 `IP设计 · 默认`（将 `默认` 拆为右侧弱化小号 `Badge`）；按钮、Tab、导航等短控件的中英文混排紧贴无空格（如 `导出PDF`、`AI摘要`）；仅在用户确实需要复制编码的开发者配置页或真实重名消歧场景中，才以视觉降级的副行/淡色等宽辅列呈现编码。

失败信号：渲染出 `专业服务（professional_services）`、`平台口径（不按领域过滤）`、`IP设计（ip_design）· 默认`，或在按钮中写成 `导出 PDF`、`AI 摘要`。
