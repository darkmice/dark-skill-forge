---
name: ccpm
display_name: CCPM 规范内核多投影法
display_name_en: "CCPM: Canonical Core-Projection Method"
description: 使用 CCPM（规范内核—多投影法）先判断问题是否值得升维（默认不升维，谁升维谁举证），按 Tier 0 局部直修、Tier 1 轻收敛、Tier 2 完整 CCPM 分级处理，只对真正跨独立消费者、协议或角色的重复语义建立统一事实内核、责任边界和可验证投影。适用于局部问题反复暴露跨端契约缺口、多方事实源漂移或高风险跨入口重构；绝不为单一 owner、假想未来需求或简单共享函数可解决的问题硬套平台化重流程。
description_zh: "先证再升维：区分局部直修、轻收敛与完整规范内核—多投影法，只对真实跨端漂移做系统收敛。"
description_en: "Burden-of-proof architectural convergence: separate local fix, lightweight single-source extraction, and full Canonical Core-Projection only for proven cross-consumer drift."
examples_zh:
- "按 CCPM 判断三个端的订单状态漂移是否需要统一内核并收敛"
- "用 CCPM 分析为什么这个 Bug 在 Web、移动端和后台都要修一遍"
- "不要打补丁，先用 CCPM 判断这是只需抽共享模块还是需要统一事实内核"
examples_en:
- "Use CCPM to verify whether order-state drift across clients needs a canonical core"
- "Use CCPM to analyze why this bug keeps recurring across Web, mobile, and worker"
- "Instead of patching, use CCPM to decide between a shared module and a canonical core"
version: 1.1.2
author: "dark"
license: MIT
---

# CCPM：规范内核—多投影法

CCPM（Canonical Core–Projection Method）是一套**克制的事实源收敛方法**：只在真实存在跨消费者语义漂移或权威分裂时，找到应成为唯一权威的契约、状态机、数据模型或规则内核，再向 UI、API、任务、Agent、缓存、通知等消费者生成受控投影。

**总原则：默认不升维，谁主张升维谁举证。** 目标不是显得“高维”或把问题做大，而是用最小必要抽象消除已发生的重复判断与跨端漂移；能用局部修复或同仓共享模块干净解决的问题，绝不硬套重型架构仪式。

## 适用边界与三级阶梯

先把问题归入能解决根因的**最低档位**，禁止越级拔高：

| 档位 | 触发事实（基于真实代码与消费者） | 处理方式 |
|---|---|---|
| **Tier 0 · 局部直修（退出 CCPM）** | 根因局限在单一 owner、单一执行路径，没有真实第二消费者或共享契约 | **立即退出 CCPM**，跳过第 2–7 步与文末质量门槛，直接做最小正确修复 |
| **Tier 1 · 轻收敛（同仓单一事实源）** | 同仓库/同团队内有 2–3 处重复（如多个页面共享校验规则、同仓前后端共用枚举/DTO），抽一个共享函数、共享 schema 或单一配置文件即可彻底消除重复 | 只做最小单一事实源提取与调用方收敛；**不建 7 列 Projection Ledger、不编 `C-*/P-*` 编号、不做重型决策记录与迁移仪式** |
| **Tier 2 · 完整 CCPM** | **必须同时满足**：① 已有 ≥2 个**真实存在（非假想）**且独立演进的消费者/协议/服务/角色发生语义漂移、重复安全判断或权威冲突；② 简单共享函数/库无法解决 owner、授权、状态一致性或独立发布兼容问题；③ 抽象消除的重复与漂移成本**明确大于**新增概念、映射与迁移成本 | 执行完整第 2–7 步与质量门槛 |

反过度升维硬规则：

- **禁止为假想未来消费者提前建核**：“以后移动端/新协议/Agent *可能*会复用”不是进入 Tier 2 的理由；没有真实第二消费者前，遵循最小实现；
- **用户口头要求“系统性 / 不要打补丁 / 统一架构”只触发第 1 步核查，不自动跳级到 Tier 2**：若事实核查表明问题只需 Tier 0 根因修复或 Tier 1 共享模块，坦诚说明为什么不需要升维并直接用更简单方案解决；
- **抽象不能只增加间接层**：如果提炼出的“内核”没有实质删除重复分支、规则或同步成本，就是伪升维，必须回退。

CCPM 不是“所有问题都新建平台、中心服务或重型抽象层”。

## 核心术语

- **Canonical Core**：真正的权威内核，可以是领域契约、数据模型、状态机、规则、Policy、事件或设计系统，不必是单一服务。
- **Projection**：内核面向某个消费者的表示或接口，例如 UI、DTO、API、Agent Tool、缓存、通知或报表。
- **Adapter**：完成协议/运行环境转换的实现。Adapter 不拥有业务语义。
- **Invariant**：无论入口、协议、语言、角色和环境如何变化都必须成立的规则。
- **Fallback**：迁移或能力不足时可选的兼容路径；一旦使用，必须有范围、指标和退出条件。

不要按技术表象给 Adapter 排高低。API、页面动作、任务、人工流程或批处理只要真实承载执行并服从同一内核，就可以是一等 Projection。应分别审查“谁作决定”“怎样执行”和“如何呈现”，不能把其中一层的问题误判成另一层的错误。

## 工作流

### 1. 第一性原理审视与档位裁决（硬退出闸门）

读取当前事实源、调用链、消费者、配置、测试定义/历史结果和文档；此处是建立事实与验证计划，不提前执行常规测试或检查。先从第一性原理穿透表象：

- **底层需求与问题重审**：用户真正想解决的底层目标是什么？是否把**症状误认为原因**、把**手段误认为目标**？其他地方是否也存在同样的问题？若存在更本质、更值得解决的问题，直接指出来；
- **事实边界拆解**：区分用户目标、表面症状、已确认事实（真实消费者数量、独立演进与漂移证据）、合理推测，以及未知或必须由用户决定的取舍；
- **本质方案不等于重平台**：第一性原理下的最本质方案，可能是 3 行根因直修或删除冗余（`Tier 0/1`），只有真实跨端漂移才需要统一内核（`Tier 2`）。

随后必须先给出**档位裁决（`Tier 0 / Tier 1 / Tier 2`）**与举证：

- **权威未定提前停门**：若现有代码、配置与文档互相冲突且无法证明谁拥有真实业务权威（例如多处配置/表/文档并存但归属未定），**在此步直接停门**——报告“尚不能确定统一内核”、列出决定性查证路径与有权拍板的业务 owner，**禁止**继续绘制 7 列 Projection Ledger、分配 `U-*/V-*` 编号或提前推荐具体内核迁移方案；
- **判为 `Tier 0`**：立即退出 CCPM，跳过第 2–7 步与文末 9 条质量门槛，直接给最小根因修复（或移交常规实施审查）；对外**不要**罗列“已跳过第 2–7 步/9 条门槛”等框架元话术；
- **判为 `Tier 1`**：跳过第 2–7 步的重型账本、稳定 ID 编号与迁移仪式，只列出共享事实源位置、受影响调用方和最小验证点，直接完成轻收敛；同样**不输出**框架元话术；
- **判为 `Tier 2`**：列出驱动升维的真实消费者清单与成本收益依据后，才进入第 2 步。如果不同假设会导致不同内核，不要先写抽象；列出决定性证据和待裁决项。

### 2. 建立投影账本（仅 Tier 2）

至少登记：

```text
source / canonical definition
transform / mapper / generator
projection / adapter / sink
consumer
policy / authorization / data boundary
state / persistence / cache
test / docs / observability
```

从 source 正向追到消费者，再从消费者反向追到 source。发现同一规则有多份定义时，先标出实际 authority，不要凭命名判断。

### 3. 选择 Canonical Core

候选内核必须同时满足：

1. 靠近真实业务 owner；
2. 能表达稳定语义，而不是当前页面或协议细节；
3. 可以生成或校验多个投影；
4. 能承载版本、权限、状态和验证边界；
5. 引入后能删除重复决策，而不是增加一层同步。

若没有候选满足这些条件，报告“尚不能确定统一内核”，不要虚构中央平台。

### 4. 定义不变量和字段权威

先穷举所有**隐式不变量**（状态合法性、守恒关系、单调性、权限边界、幂等与顺序假设），将其显式化并对每条不变量给出**确定性/形式化推导证明**，或主动构造**反例**证伪原设计中的隐含假设；不要靠打补丁掩盖被破坏的不变量。

随后逐项拍板：

- 谁定义 canonical ID、schema 或状态机；
- 谁认证 actor，谁在最终 sink 授权；
- 谁定义风险、确认、幂等和数据策略；
- 谁执行，谁验证结果，谁负责审计；
- 冲突时是覆盖、取交集还是构建失败。

默认规则：各职责权威约束取交集，任一安全/权限边界拒绝即拒绝；Projection/Adapter 只能收窄，不能扩大。

### 5. 设计 Projection

每个 Projection 只做消费者需要的转换：

- 明确输入输出与 canonical identity；
- 不复制领域状态机、价格计算、owner 推断或授权规则；
- 动态可用性只能收窄；
- 不兼容变化有版本和迁移；
- projection 集合能与 source 自动或人工对账。

同时把三个维度分开：

```text
decision / planning：谁决定目标和下一阶段
execution：通过 API、服务、任务、界面或人工怎样真正执行
presentation：用户如何看见、理解、暂停和接管
```

优化其中一层，不得无证据删除另外两层已有价值。先证明瓶颈属于决策、执行还是呈现，再改变对应机制。

若任务处于 Tier 2 且涉及 Agent、LLM、MCP、WebMCP、Tool 或 Skill 的**多入口复用、真实状态/外部副作用、权限隔离或交互确认**，必须读取 [Agent/Capability 专项](references/agent-capability.md)。纯只读、单路径、无副作用的简单 LLM 调用（如单页摘要或一次性文本转换）不要套用重型 Capability Contract。

若任务进一步涉及浏览器 Agent、WebMCP、页面语义工具、DOM/鼠标/键盘执行、动态工具目录或页面快照，必须同时读取 [Browser Agent 专项](references/browser-agent.md)。普通 LLM、RAG、后端 Agent 或非页面 Tool 任务不要加载该专项。

若需要选择不同领域的内核形态，读取 [常见领域模式](references/domain-patterns.md)。

### 6. 规划迁移，不默认瞬时替换

迁移单位是完整纵向切片：core、policy、executor、projection、consumer、test、docs 和观测一起闭环。

- 先冻结事实基线和覆盖账本；
- 在实施前定义每个纵向切片的阶段完成条件与验证矩阵；单个文件、问题或小修复不能临时当成阶段；
- 根据可逆性、兼容性和数据一致性选择版本并存、feature detection/flag、原子切换或其他策略；
- 只有旧路径不会破坏一致性或安全边界时才把它作为 fallback，并记录使用指标；
- 新路径真实 E2E 后才删除重复；
- 使用了 fallback 却没有退出条件时，不得称为迁移完成。

### 7. 用证据关闭任务

CCPM 负责定义要验证的不变量、Projection、消费者和失败场景，不拥有组合模式下测试与检查的执行调度。若任务进入实施，完整读取并加载 [Dark Tribunal](../dark-tribunal/SKILL.md)：先完成纵向切片实现与 Dark Tribunal 审核/集中修复，再由 Dark Tribunal 在阶段闸门统一运行 test、check、lint、typecheck、build、E2E 或真实操作；不要在每个 Projection 或小修复后重复执行。若任务仅为分析或架构设计，不运行实现验证并明确边界；若实施所需的 Dark Tribunal 缺失或不可读，只交付 CCPM 结构与验证矩阵，并把实施闭环标记为 `unavailable`，不得模拟其审核或宣称阶段完成。

验证至少覆盖：

- 正常路径；
- 权限、owner/tenant、空值和错误类型；
- 每个 Projection 的同语义对账；
- 旧客户端、降级、重试、并发和部分失败；
- 反例、其他支持语言和真实 E2E；
- “调用成功但目标状态未达成”的 verifier 场景。

测试通过只证明测试观察到的范围。生产、外部系统或真实用户链未验证时明确披露。

## 与 Dark Tribunal 的阶段验证交接

CCPM 向 Dark Tribunal 交接独立的 `V-*` 验证记录；存在迁移时，每个 `V-*` 关联对应的 `M-*` 纵向切片：

```text
V-* / related M-* / stage boundary / completion condition
validation matrix：invariant / projection / consumer / scenario / expected evidence
validation status：planned / deferred-until-review / running / passed / failed / blocked
```

- `planned` 只表示验证已设计，不表示运行或通过；
- Dark Tribunal 接管实施/审查后，CCPM 不再启动同一批验证；
- 审核期间发现新的消费者或不变量时，更新原验证矩阵，仍留到阶段末集中执行；
- 集中验证失败若暴露内核、字段权威或迁移边界错误，先更新对应 `C-* / I-* / P-* / M-*`，再交回 Dark Tribunal 批量修复、关闭审查与定向重验；
- 用户明确要求 TDD、项目硬性门禁或安全 Blocker 的例外，由 Dark Tribunal 记录原因并控制最小执行范围。

## 交付形态与精炼纪律

7 列投影账本、稳定 ID（`C-*/I-*/P-*/M-*/U-*/V-*`）和决策记录模板是 **Tier 2 多切片实施与三剑客交接的内部结构工具**，不是所有任务都必须倾倒给用户的固定八股文。对外交付严格遵循以下边界：

- **Tier 0 局部直修**：一句话说明为何不需要升维，直接修复或交付最小方案；**禁止**输出 CCPM 术语、空白表格或“已跳过第 2–7 步与质量门槛”等框架元话术；
- **Tier 1 轻收敛**：说明抽出的单一事实源（共享模块/schema/配置）及受影响调用方，**不输出** 7 列投影账本、稳定 ID 编号、决策记录模板或框架元话术；
- **权威未定停门**：直接列事实冲突、决定性查证项与待拍板 owner，保持只读；**不输出** 7 列投影账本、`U-*/V-*` 编号或过早的迁移设计；
- **Tier 2 纯只读分析/诊断**：用清晰自然的中文结构交付症状与根因、Canonical Core、责任/授权边界、迁移与验证要点；**不默认倾倒** 7 列大表、`C-*/P-*/V-*` 内部编号，也**不主动提及**用户未调用的内部 companion 名称（如 `Dark Tribunal`）；
- **Tier 2 架构/RFC**：按需裁剪使用 [CCPM 决策记录模板](references/decision-record.md)，拍板内核、不变量、责任和迁移门槛；
- **Tier 2 实现/重构（含三剑客联合交接）**：仅在进入真实多切片实施且需要向 Dark Tribunal 交接时，启用 `C-*/I-*/P-*/M-*/U-*/V-*` 稳定 ID 与 `V-*` 验证矩阵，再交由 Dark Tribunal 完成实施、审核与阶段末集中验证。

维护或评测 CCPM 本身时，使用 [行为场景](references/behavior-cases.md) 检查应进入、应降级/退出、反过度升维、信息不足、授权边界和专项路由，不能只依赖 frontmatter 或链接校验。

## 质量门槛（仅 Tier 2 完整 CCPM 适用）

Tier 0 与 Tier 1 退出或轻收敛时，**不得**为了填空强行回答以下问题。进入 Tier 2 完整 CCPM 时，完成前应能明确回答：

1. 真正问题是什么，哪些只是症状，为什么 Tier 0/1 无法解决？
2. Canonical Core 是什么，为什么它有权威，且能明确删除重复决策？
3. 每个字段和不变量由谁负责？
4. 有哪些 Projection/Adapter，是否存在第二事实源？
5. Adapter 是否扩大了权限或复制业务规则？
6. 是否把决策频率、执行机制和用户呈现错误地绑定在一起？
7. 如使用 fallback，其范围、指标和退出条件是什么？
8. 哪些证据证明跨投影一致，哪些仍未验证？
9. 验证矩阵是否只由 Dark Tribunal 在审核关闭后集中执行，是否避免按文件、Projection 或小修复重复运行？

答不出来时不要用“高维方案”“平台化”“统一架构”等抽象词宣称完成。
