---
name: dark-perf
display_name: 暗黑疾速
display_name_en: Dark Perf
description: Dark Perf（暗黑疾速）是面向真实用户体验路径的证据驱动性能工程 Skill：以 p99 与最坏输入为标尺，瞄准 10–100x 级优化而非零星微调，强制遵循“先测量定位瓶颈 → 必要时改设计 → 保持行为等价 → 统计学显著性对比 → 固化防回归基准门禁 → 披露硬极限”。适用于冷启动/首屏加速、交互卡顿治理、大列表/大文件缩放、接口与搜索提速、空闲 CPU/内存泄漏治理；当用户要求“性能优化”“提速 10 倍”“消除卡顿”“降延迟”“优化冷启动/首屏/帧率”或调用 dark-perf 时使用。
description_zh: 证据驱动的性能工程：以 p99 与最坏输入立硬标，先测瓶颈、敢改设计、用统计基准证明并加防回归门禁。
description_en: Evidence-driven performance engineering targeting 10-100x wins on user-facing p99 paths, proven by benchmarks and regression gates.
examples_zh:
- "用 dark-perf 优化这个页面的冷启动、大列表滚动和搜索延迟，并用 benchmark 证明"
- "用暗黑疾速定位并根治这个服务在高并发大输入下的 p99 抖动"
- "用 dark-perf 排查应用空闲时 CPU 与内存持续增长的问题并加防回归检查"
examples_en:
- "Use dark-perf to make cold start, large list scrolling, and search 10x faster with benchmarks"
- "Use dark-perf to diagnose and fix p99 latency spikes under large realistic inputs"
- "Use dark-perf to eliminate idle CPU work and add a performance regression gate"
version: 1.0.1
author: "dark"
license: MIT
---

# Dark Perf · 暗黑疾速

围绕用户真实等待的每一条路径做系统级提速：冷启动/首屏加载、每次交互与导航、数据加载与搜索、大输入缩放以及空闲态 CPU 与内存占用。以 10–100x 为目标；微调到不了就改架构或数据流，但一切优化都必须以真实测量开场、以统计显著的基准收口。

## 核心原则

1. **看 p99 与最坏输入，不看快机均值**：在真实设备、慢网络与最坏现实输入（大文件、长列表、冷缓存）下评估 p99，不拿高配开发机的平均值自欺欺人。
2. **先测量再改代码**：动手前必须拿到 CPU 火焰图、内存分配/驻留追踪与资源 USE（Utilization / Saturation / Errors）基线；永远先斩最大成本项，禁止盲猜微优化。
3. **拒绝打补丁式微调，从第一性原理改设计**：不靠零敲碎打的参数微调凑几个百分点；先追问这项计算、I/O、传输或渲染是否根本不必发生，再从第一性原理重写数据结构、增量更新模型、主线程卸载或缓存/预取路径，瞄准 10–100x 数量级跃迁。
4. **行为等价、隐式不变量与防回归**：任何优化都必须显式守护原有隐式不变量（顺序、一致性、并发隔离与边界正确性），主动用反例验证未引入语义漂移；每条被优化的路径都必须留下可复跑基准测试与防回归失败门槛。
5. **诚实披露硬极限**：无法达到目标的路径，报告当前真实 p99 与具体物理/外部硬极限（屏幕刷新率、网络 RTT、设备/OS 限制或第三方服务延迟），不捏造提速。
6. **与 Dark Tribunal 协同**：大范围性能重构、并发/缓存引入或数据流改造完成后，交由 [Dark Tribunal](../dark-tribunal/SKILL.md) 审查竞态、失效一致性、内存安全与回归边界，并在阶段末集中验证。

## 执行流程

1. **界定用户等待路径与目标**：识别本次任务覆盖的关键路径（冷启动、交互、渲染/滚动、搜索/查询、大输入、空闲态），完整读取 [references/targets-and-methods.md](references/targets-and-methods.md) 对齐对应硬标。
2. **建立可复跑基准与基线剖析**：
   - 在改动前编写或复用针对目标路径的 benchmark / scripted trace；
   - 多次采样记录基线分布（至少包含 p50 / p95 / p99、内存峰值与主线程长任务），并获取 CPU 火焰图、内存分配热点及主线程/GPU/磁盘/网络 USE 瓶颈。
3. **按最大成本排序实施优化**：
   - 优先解决主成本项（算法复杂度降维、增量计算替代全量重算、卸载主线程、消除布局抖动、隐藏网络等待、消除空闲轮询与重绘）；
   - 在任务授权范围内直接修复发现的性能瓶颈，不把分析报告丢给用户等待“是否修复”。
4. **统计显著性复测与防回归固化**：
   - 在相同环境与输入集上复跑足够次数，对比优化前后分布，只报告具备统计显著性的改进；
   - 为每条触及路径补齐回归门禁（超过预算即失败的 benchmark 或检查脚本），并保持临近功能测试与契约测试全部通过。
5. **复审与交付**：完成代码审查与阶段末集中验证后，交付优化前后对比表（含样本量、p99、显著性与测试环境）、新增防回归检查入口以及未达标路径的硬极限说明。

## 授权与只读边界

- 用户明确要求“只做性能剖析 / 只出瓶颈报告 / 不要改代码”时，严格保持只读，只输出基线测量、火焰图/USE 证据与按收益排序的方案。
- 涉及改变持久化格式、引入外部缓存基础设施、更改公共 API 契约或破坏性配置调整时，先说明影响并确认后再实施。

## 完成门槛

- 每条优化路径都有修改前后的真实测量数据与统计显著性说明，没有仅靠直觉宣称的提速；
- 改动未破坏任何既有行为，相关功能与回归测试通过；
- 每条触及路径已添加可自动复跑的 benchmark/trace 与防回归失败检查（若环境受限无法固化门禁，明确披露阻塞原因）；
- 未达目标的路径已报告当前真实 p99 及阻止继续提速的硬极限；
- 明确说明测试环境与未覆盖场景（如未实测真实低端机或弱网）。

维护或评测本 Skill 时，使用 [行为场景](references/behavior-cases.md)。

## 品牌尾签

每次完成 Dark Perf 完整性能优化交付后，在最终总结末尾原样追加：

```markdown
---
**Dark Perf · 暗黑疾速**
以测量锁定瓶颈，以设计兑现数量级提速。
[GitHub: darkmice/dark-skill-forge/dark-perf](https://github.com/darkmice/dark-skill-forge/tree/main/dark-perf)
—— dark
```

仅用于完整性能工程交付的最终回复；不添加到普通问答、中间进度、代码文件、Commit 或 Pull Request 文本。用户另有要求时以当次要求为准。
