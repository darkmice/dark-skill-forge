# Spatial Co-Planarity & Cognitive Field Order（空间共面律与字段认知秩序）

> **第一性原理**：界面看起来「杂乱、业余、像拼装件」，90% 不是因为颜色不好看，而是违背了现实世界成熟工业工程的三条物理铁律：
> 1. **工业基准面共面律（Dimensional Co-Planarity）** —— 航空驾驶舱仪表盘、Braun 音响面板、Leica 机顶拨盘之所以沉稳专业，是因为**同一功能带内的所有旋钮、按键、屏幕共享同一条机械基准线**（等高、同心圆角、统一描边与基线）。
> 2. **格式塔间距单调与直接父级所有权律（Monotonic Proximity & Direct-Parent Ownership）** —— 人类依靠缝隙大小而非辅助线判断归属：组件层级树中**外层间距必须严格大于内层间距**，独立有界表面严禁 `0px` 边界碰撞；工程上 `gap` 必须由紧邻多兄弟节点的**直接渲染父容器**持有，绝不假设祖先的 `flex/grid gap` 能穿透中间状态/权限/动画包装壳。
> 3. **认知流与操作流秩序律（Cognitive Reading-to-Commit Pipeline）** —— 航空飞行进程单、瑞士网格排版、金融交易工单绝不按数据库字段顺序堆砌信息，而是严格遵循人类**「识别对象 → 判别状态 → 定位核心关系 → 读量化指标 → 执行动作」**的视觉扫描与因果依赖路径。

---

## 一、七条空间共面与间距不变量（Geometric & Dimensional Invariants）

### S1 · 全原语单一尺寸阶梯铁律（Single Unified Control Size Ladder）
**同一尺寸命名（`xs / sm / md / lg`）在所有交互原语上必须映射到完全相同的外框高度**，严禁 `Button size="sm"` 是 `32px` 而 `IconButton size="sm"` 却是 `28px`（这种命名分裂会迫使开发者在工具条里用 `IconButton size="md"` 去凑 `Button size="sm"`，必然导致系统性漂移）：

| 尺寸档位 (`size`) | 统一外框高度 (`--ctrl-h-*`) | 适用区域 | 耦合图标尺寸 | 耦合字号 | 耦合圆角 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `xs` | `28px` (`--ctrl-h-xs`) | 表格行内操作、检视器动作条、分页器、紧凑弹层 | `13px–14px` | `11.5px` | `calc(var(--radius-control) - 1px)` |
| `sm`（工作台默认） | `32px` (`--ctrl-h-sm`) | 页面顶栏 `ViewToolbar`、表格工具条 `DataTableToolbar`、抽屉表单控件 | `14px` | `12.5px` | `var(--radius-control)` (`8px`) |
| `md` | `36px` (`--ctrl-h-md`) | 常规独立表单、设置页主控件 | `15px` | `13px` | `var(--radius-control)` |
| `lg` | `40px` (`--ctrl-h-lg`) | 登录页、引导向导、Hero 搜索与主提交区 | `16px` | `13.5px` | `calc(var(--radius-control) + 1px)` |

- **强制覆盖范围**：`Button`、`IconButton`、`Input`、`DebouncedSearchInput`、`SelectInput`、`Combobox`、`SegmentedControl`、`NumberStepper`、`DatePicker`、`ActionMenu` 触发器，**全部 100% 消费同一套 `--ctrl-h-{xs,sm,md,lg}`**。
- **单图标方盒铁律**：`<IconButton size="S">` 必须是严格正方形 `height === width === --ctrl-h-S`（唯有嵌套在 `<Input trailingSlot>` 内部的小清除/显隐按钮使用专用 `inline` 尺寸 `22px`）。

### S2 · 工具条与控制区零高度方差与同圆角铁律（Toolbar `Δheight === 0px` & Radius Parity）
- 同一水平区域（`[data-control-zone]` / `ViewToolbar` / `DataTableToolbar` / 表单双列同行 / 卡片顶栏与底栏操作区）内的**所有交互控件外框高度必须完全相等（`max(h) - min(h) === 0px`）且圆角曲率完全统一**（严禁把 `10px` 方圆角选项按钮与 `9999px` 胶囊按钮并排混放）。
- **架构级根治（而非靠人工自觉）**：工具条与控制区容器通过 `data-control-zone="xs|sm|md|lg"` 向下传播 `--zone-ctrl-h`，子控件默认对齐所在区域基准高度；同时把 `SegmentedControl` 外框精确锁死为 `height: var(--ctrl-h-sm)`（`box-sizing: border-box`），消灭传统 `padding + line-height` 导致的 `31px` vs `32px` 亚像素漂移。

### S3 · 跨栏接缝齐平铁律（Cross-Pane Chrome Seam Datum）
- Master–Detail 分栏、侧栏页头与主工作区顶栏、主视图顶栏与右侧检视器（`InspectorPane`）顶栏共享**同一个顶栏高度令牌 `--chrome-header-h`（如 `54px`）**。
- 严禁左侧 `ViewToolbar` 为 `54px` 而右侧紧邻的 `InspectorPane` 顶栏为 `56px`，导致底部分割线出现 2px 断层台阶。

### S4 · 同行卡片等高与解剖对齐铁律（Card Grid Co-Planarity）
- 同一网格行（Grid Row）内的兄弟卡片必须 `items-stretch` / `h-full` 等高；
- 兄弟卡片的 Header 栏必须等高（如统一 `min-h-[42px]`），同行 KPI 卡片必须采用完全一致的三槽位结构（标签槽 → 等宽数字主值槽 `tabular-nums` → 辅助趋势/摘要槽），确保水平基线齐平。

### S5 · 输入与表单同排共面铁律（Form Row Parity）
- 同一 `grid-cols-2` / `grid-cols-3` 表单行内的 `<Input>`、`<SelectInput>`、`<Combobox>`、`<NumberStepper>` 必须同尺寸（统一 `sm` 或 `md`）、同 `FieldLabel` 高度（单行标签 + 右侧可选辅助提示，禁止一侧两行一侧一行导致输入框错位）。

### S6 · 表面连续性与去冗余分割线律（Surface Continuity & Anti-Box-Cutter Law）
- **禁止给悬浮画布风格强行画「顶栏横墙线」**：当工作台采用悬浮岛侧栏 + 开放画布 + 悬浮卡片体系（如 Daylight Precision / Linear / Arc 风格）时，页面 Header **严禁**拉一条横贯全屏的实心 `border-b` 把画布切成上下两截，让标题与 `32px` 等高工具组直接呼吸在开放画布上；
- **禁止侧栏底部「三层杂物堆」**：严禁在侧栏底部用硬 `border-t` 隔出「灰色状态盒 + 裸邮箱文字 + 一排零散按钮」的 2018 后台模板堆叠；统一收口为**单行紧凑账户触发条**（头像首字母徽章 + 8px 实时状态脉冲点 + 身份/状态副文 + 点击展开偏好与退出浮层），折叠态自然坍缩为单个头像点；
- **悬浮双翼对称律**：在悬浮侧栏工作台中，右侧检视器（`InspectorPane`）与左侧栏保持同构圆角悬浮岛形态（而非死板贴边 `border-l` 硬墙），形成呼吸感统一的建筑布局。

### S7 · 间距单调递进与直接父级所有权律（Monotonic Proximity & Direct-Parent Ownership）
- **视觉归属的单调阶梯**：任意垂直或水平层级树必须满足 `元素内微距（如 Label ↔ Control，4–6px） < 组内同级距（如 Field ↔ Field / 控件组，12–14px） < 独立有界表面距（如 Surface ↔ Surface，16–20px）`；
- **独立边界零碰撞底线**：凡表达独立语义单元、自带完整视觉边界（边框、圆角或独立底色面）的相邻可见区块——无论出现在主画布、抽屉还是弹窗中，也无论标签或类名是什么——渲染态几何缝隙必须严格大于 `0px` 且大于其内部元素间距，严禁两个圆角边框 `0px` 相撞或倒刺粘连（仅显式拼合的复合控件如分段器、表格行除外）；
- **直接父级布局所有权（防包装壳静默截断 `gap`）**：`flex/grid gap` 必须由紧邻多兄弟元素的**直接 DOM 渲染父容器**持有。当中间插入状态、加载、权限、错误边界或过渡包装组件（如 `<PageState>`、`<ErrorBoundary>`、`<Suspense>`、带根 `<div>` 的门控壳）时，该包装壳要么在布局上透明，要么把布局容器置于包装壳内部直接包裹多兄弟节点，绝不依赖外层祖先的 `gap` 穿透生效，也不靠在子元素上零散打 `margin-top` 补丁。

---

## 二、五条组件字段组合与秩序律（Cognitive Field Grouping & Order）

> 严禁按后端 Go/SQL Struct 或 JSON 键顺序直接平铺字段。每一个高频 UI 容器都必须服从确定的认知语法：

### O1 · 工具条顺序语法（Toolbar Left → Right Pipeline）
遵循 **「收敛范围 → 切换视图 → 工具辅助 → 执行提交」** 的单向阅读流：
- **左侧（筛选与收敛区）**：
  1. **主搜索框**（防抖搜索 `DebouncedSearchInput`，最左侧第一焦点）
  2. **核心主维度筛选**（如 `SegmentedControl` 状态页签，或最高频业务维度 `SelectInput`：如事件类型、绑定状态、服务商）
  3. **次级精准过滤**（如国家码、套餐等级、归属用户——文本过滤**必须防抖**，禁止每敲 1 字母触发一次网络请求）
  4. **清除筛选按钮**（仅在有激活筛选时出现，紧跟最后一个筛选器）
- **右侧（视图与操作区）**：
  1. **视图/刷新工具**（列显隐与密度 `CheckMenu`、单图标刷新 `IconButton`）
  2. **次要业务操作**（如「批量导入」，`variant="secondary"`）
  3. **唯一主 CTA**（如「新建订阅号」，`variant="primary"`，永远位于最右侧）

### O2 · 数据表列序语法（Table Column Left → Right Grammar）
遵循 **「锚点身份 → 速扫状态 → 核心业务关联（格式塔邻近律）→ 量化指标 → 时间戳 → 末端行操作」**：
1. **Col 1（身份锚点）**：人类可读名称/主标识在前（如姓名、静态 IP、Pod 名称、订阅号名），技术 ID/副标签作为第二行弱化展示；**绝不把无语义 UUID 放第一列**。
2. **Col 2（状态速扫）**：核心生命周期/健康/绑定状态（`StatusBadge` + 健康分或冷却倒计时），让运维人员一眼完成分诊；**严禁把绑定状态/运行状态埋到第 5 列末尾**。
3. **Col 3..N-2（核心业务耦合，邻近聚合）**：强关联的领域字段必须相邻组合（如「1:1 静态出口 IP + 国家/ASN」紧跟在账号状态之后，而不是被次要的 KMS 凭证提示隔断；「地域/时区」与「代理通道」紧邻）。
4. **Col N-1（量化指标 / 归属 / 时间）**：数值列强制 `tabular-nums`，配额与使用率成对呈现，次要元数据（如 KMS 密库提示、审计摘要）靠后。
5. **Col N（末端行操作）**：右对齐，高频主操作 + `ActionMenu` 溢出菜单；高危破坏操作放溢出菜单最底并用分割线隔开。

### O3 · 表单与抽屉字段分组与秩序律（Form Dependency & Symmetry）
1. **驱动与必填前置，可选自动项后置**：
   - 先选**决定下游默认值的驱动字段**（如先选 `Provider` 自动推导 `upstream_url` 与 `header_name`，再填其他项）；
   - **必填核心标识**（如 `static_ip`、`display_name`、`email`）必须在**可选自动生成 ID**（如 `egress_ip_id`、`remote_pod_id`、`sub_account_id`）之前，或同行中必填在左、可选在右。
2. **语义分组（`<FormSection>`），消灭平铺表单泥团**：
   - ≥ 4 个字段的表单必须按业务内聚性拆分为 2～4 个带小标题的 `<FormSection>`（例如：`身份与渠道` / `出口链路与上游` / `密库凭证` / `Dock 外观`），**严禁把上游 URL 拆到密钥后面、把代理 URL 插在 IP 与国家码中间**。
3. **创建与编辑 100% 同序对称（Create–Edit Symmetry）**：
   - 同一实体的 Create Drawer 与 Edit Drawer 必须保持完全一致的分组结构与字段顺序，不破坏操作者的空间肌肉记忆。

### O4 · 弹窗 / 抽屉底部与检视器动作条秩序（Commit Grammar）
- **抽屉 / 模态框底部操作栏**：高危/重置动作隔离在最左；`取消 (secondary)` 在左，`主提交 (primary)` 在最右（从左读完 → 右端落锤）。
- **检视器（`InspectorPane`）内部结构**：`顶栏（身份 + 副标识 + 关闭）` → `动作条（统一 xs 28px，高频在左、破坏在右）` → `核心特征信号条（如 1:1 RoutePatchStrip）` → `语义元数据分组（状态/绑定 → 路由/配额 → 安全/凭证 → 审计日志）`。

### O5 · 总览仪表盘倒金字塔秩序（Inverted Pyramid）
`顶栏（标题 + 刷新）` → `第一屏平衡 KPI 条（4 等宽等高卡）` → `待处理异常队列（Attention Queue，需人工干预优先）` → `资源容量分布（双卡等高）` → `高消耗排行与基础设施探针（双栏等高齐平）`。

---

## 三、常见反例拦截库（Anti-Patterns — 出现即判不合格）

| 反例症状 | 根因诊断 | 一步到位根治解法 |
| :--- | :--- | :--- |
| 工具条里 `IconButton` 28px、`Button` 32px、`SegmentedControl` 31px 高低参差 | 组件各自写死高度，同名 `size="sm"` 在不同组件含义分裂 | 全原语收口到单一 `--ctrl-h-{xs,sm,md,lg}` 阶梯 + `[data-control-zone]` + **门禁 G8 / DOM 0px 方差断言** |
| 左侧主顶栏 `54px`，右侧检视器顶栏 `56px`，底线错开 2px | 两处各自写死高度数字 | 抽离单一 `--chrome-header-h: 54px` 共享基准令牌 |
| 新建表单里把「可选自动 ID」排第一位、「必填 IP/名称」排第二位，或创建与编辑顺序完全相反 | 照搬后端 Struct 字段顺序，未做信息架构建模 | 用 `<FormSection>` 按「驱动/必填 → 关联绑定 → 凭证/外观」重构，强制 Create/Edit 同序 |
| 列表页把「绑定状态」塞到第 5 列、或把「密库提示」插在账号与出口 IP 中间 | 缺少 O2 表格列序语法 | 严格按 `身份 → 状态 → 核心关联 → 指标/次要 → 操作` 重排 |
| 表格工具条里搜索框有防抖，旁边的国家码/用户 ID 输入框没防抖 | 只给主搜索框封装了防抖，次级文本过滤裸写 `Input` | 全部文本筛选输入统一走 `DebouncedSearchInput` / 防抖钩子 |
| 鼠标划过 `×` 关闭、`⋯` 更多、`↻` 刷新、`👁` 显隐等通用图标瞬间弹出黑胶囊 Tooltip，或界面散落丑陋原生 `title=""` | 把无障碍 `aria-label` 与视觉 Tooltip 强耦合，`IconButton` 默认全量弹 Tooltip 且 `0ms` 零延迟触发 | 解耦 `label`（必填 `aria-label` 保 AX）与 `tooltip = false`（按需显式开启保 UX）；全球通用图标零视觉 Tooltip；Tooltip 引擎强制 `380ms`（图标轨 `180ms`）预热 + `320ms` 同组热扫 + 单实例互斥 + `pointerdown` 瞬灭，彻底清除原生 `title=`（**门禁 G9**） |
| 侧栏收起为 `58px` 图标轨后仍残留品牌文字，或把展开按钮与 Logo 并排挤占窄条 | 用内联 `style="display:flex"` 覆盖折叠隐藏类，未设计单中心原地切换 | 页头仅居中显示 `32×32` 品牌图标；仅 `:hover` / `:focus-within` 原地平滑淡出 Logo、在完全同一中心（`Δy === 0px`）淡入自明展开图标（不弹 Tooltip），下方菜单与底部头像同轴对齐 `32×32` |
| 相邻独立有界表面（卡片、抽屉分区、弹窗块）或表单字段垂直贴死（`0px` 碰撞）；或 `Label` 尾部塞折行说明、写“（必填）”与仅弹 Toast 报错 | 违背 S7 间距单调律，或状态/权限包装壳（带根 `<div>`）静默截断了外层祖先的 `flex/grid gap`；缺少字段级错误态原语 | 严格遵循 `元素内微距 < 组内同级距 < 独立有界表面距` 且由**直接 DOM 父容器**持有 `gap`（布局容器移入状态壳内部）；窄表单走 `Label → Control → Help` 三段排版 + 语义 `*` + 一次性字段级 `aria-invalid`/`role="alert"` 纠错；浏览器压测对主视图与展开后的 Drawer/Dialog 统一断言独立表面无 `0px` 碰撞 |
| 圆角卡片或告警条左侧出现随圆角弯折的粗彩色条（`border-left: 3px/4px solid`） | 典型 AI 模板味装饰，破坏圆角连续曲率 | 改为统一 `1px` 柔和语义边框 + 轻度语义底色 + 内部状态徽章 |
