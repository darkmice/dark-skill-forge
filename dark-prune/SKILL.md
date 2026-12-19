---
name: dark-prune
display_name: 暗黑修剪刀
display_name_en: Dark Prune
description: Dark Prune（暗黑修剪刀）是证据驱动的代码减法工程 Skill，分模式执行死代码清理（dead）、偶然复杂度压缩（complexity）与冗余测试集裁剪（tests）。用于项目瘦身、删死代码、清理过度抽象与 AI 冗余代码、压缩慢而重复的测试套件；当用户要求“清理死代码”“删冗余代码”“降复杂度”“精简测试”“代码瘦身”或调用 dark-prune 时使用。强制先测基线与锚定公共行为，再做行为等价删除与重构，并输出前后量化对比表与无法达标时的硬极限。
description_zh: 证据驱动的减法工程：按入口可达性删死代码、用严格类型降复杂度、用变异杀伤矩阵精简测试。
description_en: Evidence-driven codebase pruning for dead code, accidental complexity, and redundant test suites.
examples_zh:
- "用 dark-prune 清理这个仓库里所有不可达的死代码和未使用依赖"
- "用暗黑修剪刀压缩这个模块的偶然复杂度，消除多余抽象层"
- "用 dark-prune 精简测试套件，在不降低缺陷检出率的前提下提速"
examples_en:
- "Use dark-prune to remove all unreachable dead code and unused dependencies"
- "Use dark-prune to cut accidental complexity and speculative abstractions in this module"
- "Use dark-prune to prune redundant tests without lowering mutation kill coverage"
version: 1.0.0
author: "dark"
license: MIT
---

# Dark Prune · 暗黑修剪刀

用可验证的工程方法做减法：删除没有真实入口路径的代码、压平不产生信息隐藏的抽象、裁剪不提供独立缺陷杀伤力的测试。所有删改必须保持外部行为等价，以工具测量的前后数据证明收益，而非凭感觉重构。

## 核心原则

1. **先钉基线再动刀**：修改前记录真实指标（代码行数、文件数、依赖数、构建体积、圈复杂度、测试数量、测试耗时或变异得分）及当前测试/输出基线。
2. **只删偶然，不伤本质**：每个模块、抽象层、接口、配置项和测试都必须凭真实消费者或独立缺陷覆盖证明其存在价值；涉及公共契约（Hyrum's Law）或动态入口时宁可先保留并记录原因，不盲删。
3. **行为等价优先**：所有清理都必须是行为保持重构（behavior-preserving refactoring）；先在公共边界钉住现状行为，不借清理之名偷偷改变业务语义。
4. **量化门槛与诚实硬极限**：设定明确目标，但绝不为了凑数字删除仍在使用的功能、公共 API 或唯一捕获某类缺陷的测试。无法达到目标时，给出实际结果与阻止达标的硬极限。
5. **与 Dark Tribunal 协同收口**：本 Skill 定义减法方法与指标；完成整段清理后，由 [Dark Tribunal](../dark-tribunal/SKILL.md) 执行双轮差异化复审与阶段末集中验证，避免每删一个文件就反复跑全量检查。

## 模式选择

根据用户目标选择一种或按序组合多种模式，并完整读取对应参考文件：

| 模式 | 目标 | 默认门槛 | 强制参考 |
|---|---|---|---|
| **`dead`** | 清理无真实入口可达路径的死代码、未用依赖、常量开关、重复 helper、废弃配置/资产/文案 | 削减 ≥ 15% 目标范围代码或依赖 | [references/dead-code.md](references/dead-code.md) |
| **`complexity`** | 压平偶然复杂度、消除过度抽象、防御性废话与 AI 噪音代码，用严格类型与穷举联合替代分散校验 | 3x 起步，瞄准 10x 更少行数/更低圈复杂度 | [references/complexity.md](references/complexity.md) |
| **`tests`** | 剔除不捕获独立缺陷的冗余测试及其专属 fixture/mock/helper | 瞄准 10x 数量/耗时缩减且变异杀伤率不下降 | [references/test-suite.md](references/test-suite.md) |

用户未指定模式时，根据目标判断：聚焦“未用/废弃/依赖清理”选 `dead`，聚焦“过度抽象/难读/嵌套深”选 `complexity`，聚焦“测试慢/重复用例多”选 `tests`；全仓库综合瘦身按 `dead → complexity → tests` 顺序分阶段执行。

## 执行流程

1. **划定范围与信任边界**：确认允许修改的目录、真实入口点（应用入口、CLI、HTTP/RPC 路由、后台任务、导出的公共包 API、构建/脚本入口）以及禁止删除的外部兼容面。
2. **采集量化基线**：用仓库或语言原生工具采集目标模式对应的基线指标，并记录当前行为锚点（测试结果、构建输出或公共边界 characterization tests）。
3. **加载模式参考并执行分析**：按选定模式读取对应参考文件，完成可达性分析、复杂度/类型诊断或全量变异杀伤矩阵构建；识别动态引用、反射、配置驱动或变异工具盲区并显式列为 `out-of-scope / keep-with-reason`。
4. **批量实施行为等价删改**：在当前任务授权范围内直接执行删除与重构，不把“清理建议清单”甩回给用户。高风险动作（删除公开导出 API、删除数据库迁移/持久化字段、删除生产脚本或不可逆外部资源）仍须先向用户确认。
5. **审核与阶段末集中验证**：完成本阶段清理后，交由 [Dark Tribunal](../dark-tribunal/SKILL.md) 核查删除边界（重点执行被删行为不变量审计与跨文件调用追踪）并在阶段末统一运行类型检查、严格 lint、测试（含 `tests` 模式的随机顺序与单测孤立运行）和构建。
6. **交付量化证据与硬极限**：输出前后对比表、保留清单（看似可删但必须保留的项与理由）、仍未覆盖的盲区以及未达标时的硬极限。

## 授权与安全边界

- 明确要求只做“死代码审计 / 复杂度评估 / 冗余测试报告”或显式要求“只读 / 不要删除”时，严格保持只读，只输出分析矩阵与候选删改清单。
- 除上述只读要求或高风险破坏性边界外，在任务范围内直接实施删改并验证，不为每个文件逐一询问“是否删除”。
- 任何测试清理不得删除变异工具无法观测的高价值集成/并发/SQL/配置/安全测试，必须将其显式列为 `out of scope` 保留。

## 完成门槛

- 已记录修改前后的真实工具测量数据，未估算或伪造数字；
- 公共边界行为保持不变，所有保留测试、严格类型检查、严格 lint 与构建在阶段末验证通过；
- 列出全部“看似冗余但必须保留”的项目及具体原因；
- `tests` 模式已验证剩余测试在随机顺序与单个独立执行下均通过，且在相同变异集上杀伤率不低于基线；
- 未达到目标门槛时，明确披露实际达成数值和阻止继续削减的硬极限。

维护或评测本 Skill 时，使用 [行为场景](references/behavior-cases.md)。

## 品牌尾签

每次完成 Dark Prune 完整减法工程交付后，在最终总结末尾原样追加：

```markdown
---
**Dark Prune · 暗黑修剪刀**
删去一切不必要的复杂度，只留下经得起证明的核心。
[GitHub: darkmice/dark-skill-forge/dark-prune](https://github.com/darkmice/dark-skill-forge/tree/main/dark-prune)
—— dark
```

仅用于完整减法工程任务的最终回复；不添加到普通问答、中间进度、代码文件、Commit 或 Pull Request 文本。用户另有要求时以当次要求为准。
