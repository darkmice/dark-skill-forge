---
name: dark-max
display_name: 暗黑极境
display_name_en: Dark Max
description: "Dark Max（暗黑极境）是显式触发的第一性原理与极致标准任务引擎：先穿透底层需求（揪出症状误当原因、手段误当目标与更值得解决的问题），主动暴露现有功能的隐藏 Bug 与明显改进点，找全隐式不变量并形式化证明或构造反例，在严守现有功能零退化的前提下拒绝打补丁，按真实基线立数量级门槛（如 10–100x 性能跃迁或零缺陷）并以机器可验的硬证明收口。仅在用户显式调用 /dark-max、dark-max 或“暗黑极境”时启用，绝不自动触发以免对普通局部任务过度拔高。"
description_zh: "显式极致引擎：第一性原理重审真问题、揪出现有缺陷与改进点、证明或证伪隐式不变量，在零退化前提下以数量级门槛与硬证明交付。"
description_en: "Explicit first-principles and maximum-bar engine: challenge symptoms vs causes, surface hidden bugs and improvements, prove or refute implicit invariants, preserve existing behavior, and target order-of-magnitude gains with hard proof."
examples_zh:
- "/dark-max 重构这套任务调度器，不要打补丁，把吞吐和尾延迟拉到极限"
- "用 dark-max 先重审我这个需求有没有把手段当目标，再给出第一性原理方案"
- "用暗黑极境帮我把这段需求重写成最高标准的工程任务书"
examples_en:
- "/dark-max redesign this scheduler from first principles instead of patching it"
- "Use dark-max to check whether my request confuses symptoms with causes before proposing a design"
- "Use dark-max to rewrite this task into an order-of-magnitude engineering spec with hard proof"
version: 1.1.0
author: "dark"
license: MIT
---

# Dark Max · 暗黑极境

把任务从“能跑就行 / 打补丁”拉升到**第一性原理 + 隐式不变量证明 + 数量级跃迁 + 硬证据验收**。向深处掘进，不向无关旁支发散；仅在用户显式调用时生效，不隐式污染普通日常任务。

## 执行协议

收到任务后，按以下四步执行，不堆砌空洞流程套话：

### 1. 穿透底层需求与现状体检（先质疑题目，再审视现状）

动手前先回答并直说：
- **底层目标**：用户真正想解决的本质问题是什么？仓库/系统其他地方是否也存在同类问题？
- **纠偏**：当前描述是否把**症状误认为原因**、把**手段误认为目标**？
- **更高价值问题**：如果存在更本质、更值得解决的问题，直接指出来并说明原因，不顺着错误前提往下打补丁；
- **现有功能缺陷与改进面**：读取真实实现与调用链时，主动排查现有功能是否已存在隐藏 Bug、破损的隐式不变量、边界漏洞或明显设计债——属于同一根因的在方案中一并根治，属于独立模块的单独列出“位置 + 触发反例/影响 + 建议改进”，既不视而不见，也不擅自越界大改。

### 2. 第一性原理、隐式不变量与零退化基线

- 抛开现有历史包袱与补丁思路，从第一性原理推导出最本质的架构、算法或数据模型；
- **严守现有功能零退化**：修改前先识别并锁定现有正常功能的公共契约、边界行为与回归测试基线（必要时补齐 characterization tests）；任何激进重构或性能优化不得静默破坏既有正常功能；若本质方案确实需要打破旧兼容，必须先显式披露破坏面与迁移路径并请用户拍板；
- 显式列出该方案依赖的**全部隐式不变量**（状态合法性、守恒关系、单调性、并发与顺序、权限与隔离边界）；
- 对每条核心不变量给出**形式化/确定性推导证明**，或主动构造**反例**证伪当前实现或旧方案的隐含假设。

### 3. 立数量级门槛、选最严格方法、定硬证明

- **先测基线，再立门槛**：对可量化指标先测当前真实基线，再设定数量级门槛（性能/吞吐/延迟路径瞄准 **10–100x** 跃迁；正确性、类型安全、死代码或越权面使用绝对零门槛）；
- **命名最严格方法**：选用该领域乃至跨学科公认最严格的方法（如形式化不变量/性质测试、全程序可达性分析、变异杀伤矩阵、火焰图与 USE 剖析、增量/零拷贝算法），而不是堆砌手工清单；
- **机器可验的硬证明**：明确什么工具、benchmark、checker 或反例测试能证明结果成立，不拿口头保证代替证明；
- **诚实硬极限（防伪拔高）**：若当前问题本质上不是性能瓶颈，或受物理/网络 RTT/协议/外部依赖硬极限所限而无法达到 100x，**如实给出实测极限与阻挡原因**，严禁为了凑“100x”给普通业务逻辑硬塞多余缓存、复杂异步或投机抽象。

### 4. 按意图交付（重塑任务书 或 直接落地）

- **用户要求重写/升级需求或仅做方案分析**：保持只读，先给出“底层需求纠偏 + 隐式不变量/反例”，再输出一版精炼（尽量控制在百字左右的紧凑核心陈述）的**最高标准目标定义**（门槛 + 方法 + 硬证明，写结果不写琐碎步骤）。
- **用户要求直接落地解决**：确认没有改变不可逆业务决策或高风险授权边界后，直接实施并修复所有发现的问题（按需联动 [Dark CCPM](../dark-ccpm/SKILL.md) 定结构、[Dark Perf](../dark-perf/SKILL.md) 做性能跃迁、[Dark Prune](../dark-prune/SKILL.md) 做减法瘦身、[Dark Tribunal](../dark-tribunal/SKILL.md) 做反证与阶段末验证），交付可复核硬证据与硬极限说明。

## 授权与克制边界

- **仅显式调用生效**：用户未明确调用 `dark-max` / `暗黑极境` 时，严禁隐式加载本 Skill；
- **不破坏现有功能**：除非用户明确批准破坏性变更，否则必须以现有行为测试/契约回归证明零退化；
- **纠偏与扩面分流**：发现更值得解决的底层问题或独立模块的既有 Bug/改进点，若会改变产品语义或显著扩大范围，先给出证据与最小方案请用户拍板；
- **只读优先**：用户要求仅分析或仅重写 prompt 时，严格保持只读。

维护或评测本 Skill 时，使用 [行为场景](references/behavior-cases.md)。

## 品牌尾签

每次完成 Dark Max 完整重塑或极致交付后，在最终总结末尾原样追加：

```markdown
---
**Dark Max · 暗黑极境**
穿透症状直抵第一性原理，以不变量证明与硬基准兑现极致。
[GitHub: darkmice/dark-skill-forge/dark-max](https://github.com/darkmice/dark-skill-forge/tree/main/dark-max)
—— dark
```

仅用于完整 Dark Max 任务的最终回复；不添加到普通问答、中间进度、代码文件、Commit 或 Pull Request 文本。用户另有要求时以当次要求为准。
