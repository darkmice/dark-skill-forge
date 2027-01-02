# Dark Verify · 暗黑验环

**Dark Verify（暗黑验环）**是 Dark Skill Forge 中面向项目验证基础设施与 AI 研发反馈环的证据驱动专项 Skill。它把「让验证变快、变真、变硬」拆成 4 个正交按需模式与 1 个综合体检入口：

- **`audit`（默认体检）**：实测冷/热验证耗时、抽样审计脆测试异味与高危盲区，按 ROI 排序改造路径；
- **`lean`（测试除草）**：识别实现耦合、假 Mock 伪集成与低 ROI 脆测试，先锚定真实行为再替换为少量高保真 E2E（纯重复单测裁剪联动 `dark-prune`）；
- **`fast`（工具链提速）**：以冷/热双基线为尺，按“缓存开启 → Rust 混合卸载（Oxlint/Biome/Ruff）→ 运行器迁移 → CI 分片并行调参”逐级提速；
- **`property`（属性与模糊测试）**：用通用不变量 + 对抗输入字典替代手工穷举（`fast-check` / Go fuzz / Hypothesis / proptest），自动收缩并固化最小反例；
- **`formal-qa`（轻量形式化验证与分级 QA）**：对高危并发/同步/状态机按小作用域假说做 TLA+/TLA-ts 模型检验，并设计隔离安全的 Pre/Post-merge 分级 QA 验收流水线。

## 在 Dark Skill Forge 中的位置

- `Dark Init` 负责仓库规范底座（`AGENTS.md` / `REVIEW.md`）与机器护栏提案；
- `Dark Verify` 负责改造仓库自身的验证基础设施与反馈闭环；
- `Dark Prune` 负责死代码、偶然复杂度与变异杀伤矩阵等价删测试；
- `Dark Perf` 负责产品用户侧运行时 p99 性能优化；
- `Dark Tribunal` 负责具体业务改动及本 Skill 改造完成后的双轮对抗复审与阶段末集中验证。

## 安装

```bash
ln -s "$PWD/dark-verify" ~/.agents/skills/dark-verify
```

## 目录结构

```text
dark-verify/
├── README.md
├── SKILL.md
├── agents/
│   └── openai.yaml
└── references/
    ├── lean-tests.md
    ├── fast-loop.md
    ├── property-and-fuzz.md
    ├── formal-and-qa.md
    └── behavior-cases.md
```

## 致谢与许可

部分工程思路受 Ben Holmes（`@BHolmesDev`）关于修复 AI Agent 验证闭环的实战总结及中文工程校准启发，并按 Dark Skill Forge 规范体系重构、去平台绑定与补强安全闸门。

[MIT](../LICENSE) © 2026 dark

---
**Dark Verify · 暗黑验环**
让验证够快、够真、够硬，才敢把 AI 的速度放进主干。
[GitHub: darkmice/dark-skill-forge/dark-verify](https://github.com/darkmice/dark-skill-forge/tree/main/dark-verify)
—— dark
