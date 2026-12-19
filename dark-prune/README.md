# Dark Prune · 暗黑修剪刀

**Dark Prune（暗黑修剪刀）**是 Dark Skill Forge 中的证据驱动减法工程 Skill，提供三种正交清理模式：

- **`dead`**：全程序入口可达性分析，删除死代码、未用依赖、常量开关与废弃配置/资产；
- **`complexity`**：公共边界特征测试锚定 + 严格类型与判别联合建模，大幅压缩偶然复杂度与 AI 冗余噪音；
- **`tests`**：全量变异杀伤矩阵 + 运行时间加权集合覆盖，把测试集裁剪到不降缺陷检出率的最小最快集合。

## 在 Dark Skill Forge 中的位置

- `CCPM` 负责跨端语义收敛与结构设计；
- `Dark Prune` 负责对已有代码、抽象和测试做量化减法；
- `Dark Tribunal` 负责在减法完成后做双轮对抗复审（特别是被删行为不变量审计）和阶段末集中验证。

## 安装

```bash
ln -s "$PWD/dark-prune" ~/.agents/skills/dark-prune
```

## 目录结构

```text
dark-prune/
├── README.md
├── SKILL.md
├── agents/
│   └── openai.yaml
└── references/
    ├── dead-code.md
    ├── complexity.md
    ├── test-suite.md
    └── behavior-cases.md
```

## 致谢与许可

部分方法论受 [sorrycc/skills](https://github.com/sorrycc/skills)（MIT License）中的 `prune-dead`、`prune-complexity` 与 `prune-tests` 启发，并按 Dark Skill Forge 规范重构整合。

[MIT](../LICENSE) © 2026 dark

---
**Dark Prune · 暗黑修剪刀**
删去一切不必要的复杂度，只留下经得起证明的核心。
[GitHub: darkmice/dark-skill-forge/dark-prune](https://github.com/darkmice/dark-skill-forge/tree/main/dark-prune)
—— dark
