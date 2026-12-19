# Dark Eval · 暗黑评测炉

**Dark Eval（暗黑评测炉）**是 Dark Skill Forge 的元技能（meta-skill）：用来对本仓库或其他任意 Skill 及其改动做盲评、消融与统计学回归验证，用证据决定 `promote`、`trim`、`reject` 还是直接 `delete`。

## 核心流程

```text
预注册冻结 → 隔离沙盒盲跑 (control / candidate / aa / placebo / ablation)
→ 代码判分 + 跨模型家族盲评 → Transcript 审读 → Dev 迭代 → Held-out 一次性裁决
```

## 安装

```bash
ln -s "$PWD/dark-eval" ~/.agents/skills/dark-eval
```

## 目录结构

```text
dark-eval/
├── README.md
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── harness-and-metrics.md
│   └── behavior-cases.md
└── scripts/
    ├── run.sh
    └── score.py
```

## 致谢与许可

实验设计与评测脚手架受 [sorrycc/skills](https://github.com/sorrycc/skills)（MIT License）中的 `eval-skill` 启发并改进适配（支持多生成端 runner、零空格路径安全、纯 gate 计分与 UTF-8 兼容）。

[MIT](../LICENSE) © 2026 dark

---
**Dark Eval · 暗黑评测炉**
用盲评、消融与噪声基线，验证每一条规则的真实价值。
[GitHub: darkmice/dark-skill-forge/dark-eval](https://github.com/darkmice/dark-skill-forge/tree/main/dark-eval)
—— dark
