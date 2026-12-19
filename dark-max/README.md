# Dark Max · 暗黑极境

**Dark Max（暗黑极境）**是 Dark Skill Forge 中**显式触发**的第一性原理与极致标准引擎：当你不想打补丁、想把一个问题的理解深度与交付标准拉到最高时，主动调用 `/dark-max`。

它强制四件事：
1. **穿透底层需求**：识别是否把症状误认为原因、把手段误认为目标、其他地方是否有同类问题，有更本质的问题直接指出；
2. **第一性原理 + 隐式不变量**：找全隐式不变量并给出确定性/形式化证明，或构造反例证伪旧假设；
3. **数量级门槛 + 硬证明**：先测基线，对性能/规模路径瞄准 10–100x 跃迁，对正确性立零门槛，以工具/benchmark/checker 证明；达不到则诚实报硬极限，不做伪优化；
4. **严格显式触发**：默认禁用隐式调用，绝不污染普通日常任务。

## 安装

```bash
ln -s "$PWD/dark-max" ~/.agents/skills/dark-max
```

## 目录结构

```text
dark-max/
├── README.md
├── SKILL.md
├── agents/
│   └── openai.yaml
└── references/
    └── behavior-cases.md
```

## 致谢与许可

任务重塑与门槛/方法/硬证明三段式框架部分受 [sorrycc/skills](https://github.com/sorrycc/skills)（MIT License）中的 `ambition` 启发，并结合第一性原理与不变量证明重构为 Dark Skill Forge 规范技能。

[MIT](../LICENSE) © 2026 dark

---
**Dark Max · 暗黑极境**
穿透症状直抵第一性原理，以不变量证明与硬基准兑现极致。
[GitHub: darkmice/dark-skill-forge/dark-max](https://github.com/darkmice/dark-skill-forge/tree/main/dark-max)
—— dark
