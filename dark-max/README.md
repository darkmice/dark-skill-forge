# Dark Max · 暗黑极境

**Dark Max（暗黑极境）**是 Dark Skill Forge 中**显式触发**的第一性原理与极致标准引擎：当你不想打补丁、想把一个问题的理解深度与交付标准拉到最高时，主动调用 `/dark-max`。

它强制五件事：
1. **常规问题早退**：日常常规解法就能搞定的事直接给答案并停止，绝不装深沉硬拆；
2. **穿透底层需求与事实/假设划线**：用不含方案的一句话锁定真实目标，只把本会话亲手核验的当事实，用五连问拆穿高权重假设与失效历史限制，并主动暴露现有功能的隐藏 Bug 与明显改进点；
3. **第一性原理 + 隐式不变量 + 零退化守护**：切碎定价求最小本质版本，高不确定性决策先仅凭事实造 3 路线并做投入前最便宜证伪测试；锁死现有功能零退化基线，穷举并证明或证伪隐式不变量，禁用行话糊弄；
4. **数量级门槛 + 硬证明**：先测基线，性能/规模路径瞄准 10–100x 跃迁，正确性立零门槛，以工具/benchmark/checker 证明；达不到诚实报硬极限，不做伪优化；
5. **严格显式触发**：默认禁用隐式调用，绝不污染普通日常任务。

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

任务重塑三段式框架与第一性原理假设拆解原语受 [sorrycc/skills](https://github.com/sorrycc/skills)（MIT License）中的 `ambition` 与 `first-principles` 启发，并结合隐式不变量证明、现有功能零退化守护与现状缺陷排查重构为 Dark Skill Forge 规范技能。

[MIT](../LICENSE) © 2026 dark

---
**Dark Max · 暗黑极境**
穿透症状直抵第一性原理，以不变量证明与硬基准兑现极致。
[GitHub: darkmice/dark-skill-forge/dark-max](https://github.com/darkmice/dark-skill-forge/tree/main/dark-max)
—— dark
