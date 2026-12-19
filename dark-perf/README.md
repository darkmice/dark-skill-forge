# Dark Perf · 暗黑疾速

**Dark Perf（暗黑疾速）**是 Dark Skill Forge 中的证据驱动性能工程 Skill，聚焦用户真实等待的每一条路径（冷启动、交互、帧预算、大输入、空闲态），用“测量 → 改设计 → 统计显著对比 → 防回归门禁 → 披露硬极限”替代无根据的局部微调。

## 在 Dark Skill Forge 中的位置

- `Dark Perf` 负责建立 p99 基准、剖析瓶颈、实施数量级提速与固化防回归检查；
- `CCPM` 在性能瓶颈源于跨端重复计算或数据流分裂时协助重构单一事实源；
- `Dark Tribunal` 负责审查性能改动引入的并发竞态、缓存一致性与回归边界。

## 安装

```bash
ln -s "$PWD/dark-perf" ~/.agents/skills/dark-perf
```

## 目录结构

```text
dark-perf/
├── README.md
├── SKILL.md
├── agents/
│   └── openai.yaml
└── references/
    ├── targets-and-methods.md
    └── behavior-cases.md
```

## 致谢与许可

核心性能硬标与基准方法论受 [sorrycc/skills](https://github.com/sorrycc/skills)（MIT License）中的 `go-faster` 启发，并按 Dark Skill Forge 规范重构整合。

[MIT](../LICENSE) © 2026 dark

---
**Dark Perf · 暗黑疾速**
以测量锁定瓶颈，以设计兑现数量级提速。
[GitHub: darkmice/dark-skill-forge/dark-perf](https://github.com/darkmice/dark-skill-forge/tree/main/dark-perf)
—— dark
