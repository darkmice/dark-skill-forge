# Dark UI · 暗黑灵韵

**Dark UI（暗黑灵韵）**是 Dark Skill Forge 中的 Web/UI 风格创作与工程门禁 Skill：将**基于项目背景的原创美术指导**（`references/art-direction-and-style-creation.md`、三异构世界观提案）、**底层工程物理与浏览器实战门禁**（`DESIGN.md` 双记录否决记忆、频率门控动效、去说明书文案纪律、分级 G1–G11 静态审计、文案翻倍 Break 压测、无代码盲审与三方案脱困）以及**可选的跨产品 Base-to-Soul 双层底座**融为一体。

> **核心原则**：Base 只定底层工程物理规范，绝不是新建项目的默认视觉母版；除非用户明确指定搭建或复用跨产品 Base 体系，否则新项目必须根据自身语境创造专属 UI 风格。

## 三种工作模式

- **Mode A · 原创风格创作（新项目 / 落地页 / 品牌站，默认）**：从项目背景与物理隐喻出发，先交付 3 个视觉世界观完全异构的方向提案供点选，绝不套用 Base 控制台骨架；采用 `--profile brand` 门禁验收；
- **Mode B · 存量精修与门禁压测**：尊重现有视觉体系，专注对齐、交互、文案、动效与 Break 压测精修；
- **Mode C · 跨产品 Base-to-Soul 双层底座（按需显式启用）**：物理隔离通用底座与 6 维产品灵魂扩展包，配套 OKLCH 生成器、DTCG 编译器与 `--profile console` 严格隔离审计门禁。

## 安装

```bash
ln -s "$PWD/dark-ui" ~/.agents/skills/dark-ui
```

## 目录结构

```text
dark-ui/
├── README.md
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── art-direction-and-style-creation.md
│   ├── base-32-primitives.md
│   ├── behavior-cases.md
│   ├── css-capability-tiers.md
│   ├── design-memory-and-gates.md
│   ├── enterprise-console-patterns.md
│   ├── motion-and-modern-css.md
│   ├── motion-dev-react.md
│   ├── product-soul-archetypes.md
│   ├── six-plane-contract.md
│   └── spatial-ergonomics-and-order.md
├── resources/
│   └── liquid-glass/
└── scripts/
    ├── audit_base_isolation.mjs
    ├── compile_dtcg_tokens.mjs
    └── generate_12step_palette.mjs
```

## 致谢与许可

`DESIGN.md` 双记录否决机制、频率门控动效、文案纪律、Break 压测与三方案脱困机制受 [sorrycc/skills](https://github.com/sorrycc/skills)（MIT License）中的 `frontend-rails` 启发并融合整合。

[MIT](../LICENSE) © 2026 dark

---
**Dark UI · 暗黑灵韵**
一底座守住工程物理，千产品长出专属灵魂。
[GitHub: darkmice/dark-skill-forge/dark-ui](https://github.com/darkmice/dark-skill-forge/tree/main/dark-ui)
—— dark
