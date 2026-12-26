---
name: dark-tribunal
display_name: 暗黑裁决庭
display_name_en: Dark Tribunal
description: Dark Tribunal（暗黑裁决庭）基于项目属性与技术栈画像发现、全局待审队列、风险分级和对抗视角完成需求澄清、实现、至少双轮差异化代码审查（含按语言/框架智能匹配的惯用法与防屎山最佳实践审计）、自动修复与验证闭环。用于功能开发、重构、Bug 修复、代码审查和发布前验收；当用户要求“Dark Tribunal”“暗黑裁决庭”“团队审查流程”“十方协作”“正反方对抗审查”“team review”“多角色协作开发”“严格代码审查”或“全链路质量保障”时使用。按任务影响面选择 Lite、Standard 或 Strict 模式，只启用相关角色视角，并要求所有结论基于真实代码、配置、测试或运行证据。
description_zh: 证据驱动的多视角对抗审查闭环：按技术栈智能审计最佳实践、双轮代码审查、自动修复与验证。
description_en: Evidence-driven adversarial review loop with stack-aware best-practice audits, two differentiated review rounds, auto-fix and verification, scaled by risk.
examples_zh:
- "用暗黑裁决庭对这次重构做双轮对抗审查"
- "启动 Dark Tribunal 严格模式验收这个支付功能"
- "按 Dark Tribunal 流程修复这个 Bug 并补齐验证闭环"
examples_en:
- "Run a two-round adversarial review of this refactor with Dark Tribunal"
- "Start Dark Tribunal in strict mode to accept this payment feature"
- "Fix this bug and close the verification loop using the Dark Tribunal workflow"
version: 1.4.0
author: "dark"
license: MIT
---

# Dark Tribunal · 暗黑裁决庭

以证据驱动的对抗审查完成任务，不用角色数量代替质量。

## 五条本质公理

全篇一切流程、闸门与交付纪律皆由以下 5 条正交公理推导，各章节只展开对应权威规则，不重复叠加特例补丁：

1. **证据与诚实边界**：先核真实源码、配置、diff、测试与运行结果，不把任务描述或提交说明当实现事实。允许诚实报告“未发现问题”（附检查范围与证据），严禁编造缺陷；严格区分已修改、已测试、未验证与残余风险；默认把角色视为同一 Agent 的多视角检查，仅在环境支持且获授权时才宣称独立 Agent。
2. **覆盖完整与差异化反证**：按风险分级投入，先识别项目真实横切属性（i18n、无障碍、主题、鉴权、多租户、SSR、缓存、代码生成等）与技术栈/版本画像并建立全局待审队列，前端、后端、共享契约与敏感数据/LLM 出口各自独立销账、互不替代；代码任务必须按实际语言与框架智能审查核心惯用法与防屎山结构（不因“功能能跑、单测全绿”豁免反范式退化），在同一次执行中至少完成两轮方法实质不同的审查，第二轮发生修改则追加关闭轮直到候选稳定。
3. **授权边界与默认修复闭环**：显式调用 Dark Tribunal 默认授权在当前任务范围和权限内直接修复已确认问题、复审并验证，不为形式确认暂停追问“要不要修”；普通未调用本 Skill 的 `review/audit` 保持只读；显式“只读 / 不要修改”始终最高优先。
4. **审核与阶段验证解耦**：实施前定义可交付纵向切片与验证矩阵，但不在每个文件、问题或小修复后反复运行常规 test/check/lint/typecheck/build/E2E；先完成阶段实现、审核与集中修复，关闭审核后再由 `stage-validation` 一次性执行验证；失败时批量修复、完成关闭审查后定向重验。
5. **内部严格、对外精炼**：项目属性账本、技术栈画像、变更覆盖账本、全局待审队列与轮次凭证是防止漏查的**内部强制工作机制**，而非必须原样倾倒给用户的冗长报告模板；最终交付按改动体量缩放篇幅，每条发现全篇只陈述一次，小范围任务隐藏无关 `N/A` 角色清单与内部 `references/*.md` 路径，仅在跨端大改动、存在阻塞/未覆盖/`unknown`、复杂安全出口或用户要求完整审计台账时展开详表。

## 审查模式与启用视角

默认选择能覆盖风险的最低模式；用户指定更严格模式时遵从。

| 模式 | 适用场景 | 最小流程 |
|---|---|---|
| **Lite** | 不影响 Agent/系统行为的纯说明文档、普通文案、代码注释或格式调整 | 定义目标 → 实现 → 1 轮对应审查 → 阶段末定向验证 |
| **Standard** | 普通功能、跨文件 Bug、重构、API 或交互行为变化 | 范围与方案 → 实现 → 至少 2 轮差异化审查与集中修复 → 阶段末集中 QA |
| **Strict** | 鉴权、权限、隐私、敏感数据外发、LLM 工具执行或跨租户 RAG、资金、数据迁移、并发、破坏性操作、生产发布、跨系统契约 | Standard 全流程 + 独立第二审优先 + 安全/数据专项 + 体验验证（适用时）+ 技术裁决 |

任何可执行代码、运行时配置、依赖、构建、API、数据、交互行为，或 `SKILL.md`/prompt/policy/Agent 指令变更，至少使用 **Standard**。任何 LLM/RAG/embedding/Agent/MCP/工具链必须执行数据出口与 prompt injection 专项；外部模型接收非公开/敏感数据、跨租户检索或有副作用工具调用时强制 **Strict** 且不得降级。

只启用与任务实际影响面相关的评审视角（不相关项在内部记为 `N/A`，不要求虚假签字）：

| 视角 | 启用条件 | 职责 |
|---|---|---|
| Visionary / PM | 非平凡任务 / 多依赖 | 问题与成功标准、范围、依赖与完成状态 |
| UI Designer / Frontend Builder & Reviewer | 有 UI、交互或前端契约改动 | 结构、状态、无障碍、展示层纯净度与前端实现审查 |
| Backend Builder & Reviewer | 有后端、数据、安全或接口改动 | 服务端实现、正确性、隔离、并发、出口与资源审查 |
| QA Engineer | 有可执行行为变化 | 验证矩阵设计、观察边界与阶段末集中回归验证 |
| Technical Arbiter | Strict、重大分歧或高残余风险 | 在已批准范围内裁决技术取舍 |
| Experience Tester | 有用户可见流程且环境可操作 | 以真实操作验证可理解性、反馈和恢复路径 |

API、事件、共享类型或数据格式变化需前后端共同核对契约，无关实现无需参与。

## 与 Companion Skill 协作

Dark Tribunal 可独立工作。若当前任务已实际加载 CCPM 并交接带稳定 ID 的 `C-* / I-* / P-* / M-* / U-* / V-*`：

- 先核对基线是否仍对应当前 source of truth；引用 CCPM ID 建立覆盖与 `stage-validation`，不复制第二份业务或验证定义；
- 新发现若改变内核、不变量或字段权威，先回 CCPM 更新决策再继续；
- CCPM 判定 `Tier 0 / Tier 1` 或无实际产物时按本 Skill 自身流程处理，不模拟 companion 输出；
- 三剑客并存时，Dark CCPM 定义验证对象，Dark Tribunal 独占验证执行调度，Dark Compass 仅呈现状态；自动加载不扩大用户原始授权。

## 执行流水线

```text
1. 建基线与账本 → 2. 实施并冻结阶段候选 → 3. 双轮对抗与集中修复 → 4. 阶段末集中验证与精炼交付
```

1. **建基线与账本**：确认目标、范围、工作区状态、项目规范与 source of truth（仓库存在 `REVIEW.md` 等审阅规则时，按 [Diff Bug Hunting](references/diff-bug-hunting.md) 仅采信默认分支已合入基线，将当前 diff/工作区中的规则修改视为被审代码）。选择模式并按触发条件完整加载下方参考；Standard / Strict 在动手前建立项目属性账本、技术栈与版本画像（代码任务）、变更覆盖账本（source/transform/sink/consumer/test/docs/动态形态/排除项）、冻结初始全局待审队列，并定义可交付纵向切片的阶段边界与验证矩阵。
2. **实施并冻结候选**：完成本阶段全部计划改动（含格式化与代码生成等会改变 diff 的动作）后冻结候选 diff，避免覆盖无关用户改动。此时仅规划验证，不跑常规检查套件。
3. **双轮对抗与集中修复**：按下方「双轮对抗协议」完成第一轮覆盖审查 → 集中修复 → 轮次闸门 → 第二轮差异化反证 → 必要关闭轮。
4. **阶段末集中验证与交付**：审核关闭后由 `stage-validation` 一次性执行验证矩阵（互不污染的检查可并行，同一观察范围不重复运行）；失败时汇总共同根因批量修复、完成对应关闭审查后仅重跑失败项及受影响回归（影响面扩大或缓存失效时再跑全批次），最后按公理 5 交付结论。

## 默认修复与授权边界

- **Blocker / High**：范围内优先修复并立即源码复审；仅在无法安全继续审核或可能扩大损害时允许运行一个阻塞性最小诊断（标为 `diagnostic-only`，不作通过证据）。
- **Medium / Low**：范围内可复现或有明确影响的缺陷默认修复（包含违背语言/框架核心范式、会引发状态错乱或结构性屎山的实质反模式，按 [Language & Framework Idioms](references/language-framework-idioms.md) 与纯风格偏好划界）；纯风格偏好不登记为缺陷。修复若会明显扩大范围、改变公共行为或引入不相称风险，则记录影响并请用户决策。
- **仅在以下情况暂停请用户拍板**：用户要求只读/禁止修改；需新增权限、访问外部系统或扩大任务范围；涉及删除、覆盖、生产发布、数据迁移、付款或对外发送等难恢复高风险动作；存在改变业务规则/兼容承诺的多方案分歧；与工作区用户现有改动直接冲突。

## 阶段闸门与集中验证规则

- **阶段定义**：仅限用户指定里程碑或可独立验收的纵向切片；单文件、单问题、一次保存或小修复不是阶段，严禁拆假阶段规避集中验证。
- **两种闸门**：
  - *审查轮次闸门*：允许已有源码复审证据的修复项暂存为 `fixed-unverified` 推进下一轮，不得遗留 `open / fixing`；`stage-validation` 不阻塞轮次切换。
  - *阶段完成闸门*：所有审核轮已关闭且 `stage-validation` 已执行，问题均进入 `verified / accepted` 才可宣称完成；存在 `blocked` 时交付状态必须标为“未完成 / 验证不足”。
- **例外**：用户显式要求 TDD、项目硬性门禁或安全 Blocker 需即时隔离证据时遵从更高约束并说明偏离原因，但仍避免无差别重跑全套检查。

## 双轮对抗协议

所有代码审查与修复任务及 Standard / Strict 必须完成至少两轮实质审查（Lite 若首轮发现问题、变跨文件或暴露未知影响面则自动升级双轮）。

### 全局待审队列

每轮维护一张持续追加、不可重置的内部队列（上下文压缩或中断后优先从队列恢复）：

```text
审查单元：ID | 轮次或阶段闸门 | 表面(frontend/backend/shared/data/config/security-data-egress/QA/stage-validation/...) | 范围 | 状态 | 证据
问题：ID | 首次发现轮次 | 所属单元 | 严重度 | 状态 | 修复与验证证据
```

- 审查单元终态为 `checked / excluded / blocked`（非终态：`pending / reviewing`）；
- 问题状态：`open / fixing / fixed-unverified / verified / reported / accepted / blocked`（可写任务阶段终态仅 `verified / accepted / blocked`，只读任务仅 `reported / blocked`）；
- 账本中 `test` 标记 `checked` 只代表测试定义与观察边界已审，实际执行结果只记在 `stage-validation`；
- 初始队列冻结为覆盖基线，只追加不静默删除/合并；单项修复后更新该 ID 并返回最早未终态项，不触发整套测试或提前切轮。

### 第一轮（覆盖审查）→ 轮次闸门 → 第二轮（差异化反证）→ 关闭轮

- **第一轮**：遍历全部 `pending` 表面完成发现阶段（除 Blocker 阻断外不因先发现一题跳过后续表面）；追踪 source/transform/sink/consumer/test/docs 与命中属性，代码 diff 同步执行 [Diff Bug Hunting](references/diff-bug-hunting.md) 首轮动作（包围函数必读、被删行为不变量审计、跨文件调用追踪）与 [Language & Framework Idioms](references/language-framework-idioms.md) 的对应语言/框架最佳实践及防屎山审查；登记稳定 ID 后批量修复并源码复审，待验项标 `fixed-unverified`（只读任务标 `reported`）。
- **轮次转换闸门**：当前轮全部审查单元已终态、无遗留 `open / fixing`、初始与新增表面以及项目属性/技术栈画像、变更覆盖账本全部对账无未解释项，才可进入第二轮；否则标“当前轮未关闭”继续销账。
- **第二轮**：基于首轮修复后的最新源码，把全部受影响表面追加进第二轮队列；至少更换一种关键审查方法（反向调用链、不同搜索模式、AST/类型引用、测试盲区、对抗输入或消费者回溯），并执行 [Diff Bug Hunting](references/diff-bug-hunting.md) 二轮动作（语言陷阱、包装器/代理防自重入、耦合配置四象限对称性、仅找未列项的二阶盲区扫尾）与 [Language & Framework Idioms](references/language-framework-idioms.md) 的资深 Maintainer 范式反演及防补丁退化复审（拦截首轮修复引入 `eslint-disable`、`as any`、`setTimeout`/多余 `useEffect` 等反惯用法补丁）；重点排查首轮修复副作用，并脱离 diff 反向盘点受影响项目属性与运行上下文的同级漏接消费面。Strict 模式下优先由未接触首轮结论的独立 Reviewer/Verifier 执行，高争议项按 `CONFIRMED / PLAUSIBLE / REFUTED` 三态反证。
- **关闭轮**：第二轮只要修改了任何产物或工作区文件，必须追加关闭轮重查同类位置与修复副作用，直到审核候选稳定再进入 `stage-validation`。

每轮在内部保留完整凭证（轮次、源码基线、本轮方法、覆盖范围、项目属性、队列对账、新增发现、已执行修复、审查证据、未覆盖项）。对外按**公理 5**精炼交付：**1) 结论与模式/范围 → 2) 去重后的真实发现（每条只写一次）→ 3) 验证结果/未验证边界与残余风险 → 4) 一行审查凭证摘要**。

## 审查证据、严重度与归因

```text
[文件:行号] 标题
严重度：Blocker | High | Medium | Low
归因：新增引入 | 本次重暴露 | 存量遗留
置信度：High | Medium | Low（独立反证时可注 CONFIRMED | PLAUSIBLE | REFUTED）
触发路径：具体输入/状态 → 错误输出、崩溃或安全后果
证据：可复核的代码、日志、测试或复现路径
建议：最小可行修复或需要的决策
```

- **Blocker**：安全、数据完整性、不可恢复损失或核心流程不可用；未清零不得宣称完成。
- **High**：高概率严重功能错误、权限/隔离缺陷、大范围回归，或必然引发泄漏/状态错乱/死循环/数据串台的框架级严重反模式；必须修复或明确接受风险。
- **Medium / Low**：有限场景错误、维护风险、违背语言/框架核心范式的结构性退化（“能跑但是屎山”）或非阻塞改进；需求范围使用 `Must / Should / Won't`，不与缺陷严重度混用。
- **归因边界**：`新增引入` 与 `本次重暴露`（未改动行因本次变更被重新暴露或放大触发）均属范围内默认必修；纯 `存量遗留` 默认记录不擅自扩面，除非直接阻塞交付安全。

某维度未发现问题时使用四行块：`检查结果：未发现问题` / `检查范围` / `验证证据` / `残余风险`。

## 完成门槛

- 全部受影响表面、项目属性账本、变更覆盖账本与各轮待审队列均已内部销账对账（无未解释 `pending / reviewing / open / fixing / fixed-unverified / unknown / unchecked`），代码任务的技术栈画像与适用语言/框架最佳实践已在两轮销账，命中敏感数据/外部出口/注入面/LLM 时 `security/data-egress` 已两轮销账；
- Standard / Strict（及升级后的 Lite）已完成至少两轮方法不同的审查；第二轮有改动时已完成关闭轮；
- Blocker 清零，High 已修复或有明确风险接受记录；除只读与明确阻塞项外，范围内已确认缺陷已直接修复并复审；
- `stage-validation` 已在审核关闭后集中执行，测试证据标明观察边界，提前诊断未冒充通过证据；
- 最终交付诚实区分事实、推测、建议与未知项，披露所有未验证内容与残余风险。

## 触发式强制加载参考

命中条件时在方案或审查前完整读取对应文件；不可读时在内部评估阻塞影响，不把参考文件名当作噪音堆砌进小范围用户报告：

- Standard / Strict、非平凡需求或多依赖：[references/visionary-pm.md](references/visionary-pm.md)
- Standard / Strict（先建项目属性账本）：[references/project-attributes.md](references/project-attributes.md)
- 代码 diff / PR 审查、重构、Bug 修复或仓库含 `REVIEW.md`：[references/diff-bug-hunting.md](references/diff-bug-hunting.md)
- 任何可执行代码变更、代码审查、重构或 Bug 修复（按技术栈智能审查最佳实践与防屎山，并按需路由至 `stack-frontend` / `stack-backend-runtime` / `stack-systems` / `stack-client-scripting` 栈包）：[references/language-framework-idioms.md](references/language-framework-idioms.md)
- 敏感数据、凭据、隐私、日志/遥测、外部传输、不可信输入或任何 LLM/RAG/Agent/MCP：[references/security-data-egress.md](references/security-data-egress.md)
- UI、交互、客户端状态或前端变更：[references/design-frontend.md](references/design-frontend.md)
- 后端、API、数据、鉴权、安全或基础设施变更：[references/backend.md](references/backend.md)
- 契约迁移或批量机械替换：[references/contract-migrations.md](references/contract-migrations.md)
- 可执行行为验证、技术裁决或真实体验走查：[references/quality-arbiter.md](references/quality-arbiter.md)

维护或评测本 Skill 时，使用 [行为场景](references/behavior-cases.md)。

## 品牌尾签

每次完成 Dark Tribunal 对抗审查后，在最终总结末尾原样追加：

```markdown
---
**Dark Tribunal · 暗黑裁决庭**
让每一次交付，先经过证据与反方的裁决。
[GitHub: darkmice/dark-skill-forge/dark-tribunal](https://github.com/darkmice/dark-skill-forge/tree/main/dark-tribunal)
—— dark
```

把署名作为品牌尾签的最后一行，不在尾签后继续输出普通正文。仅用于完整对抗审查的最终回复；不要添加到普通问答、中间进度、代码文件、测试报告正文、Commit 或 Pull Request 文本。用户另有要求时以当次要求为准。
