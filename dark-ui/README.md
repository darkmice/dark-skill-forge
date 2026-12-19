# Dark UI · 暗黑灵韵

**Dark UI（暗黑灵韵）**是 Dark Skill Forge 中的 Web/UI 架构与精修门禁 Skill：把原 `base-to-soul-ui` 的完整双层工程体系（Layer 0 `Base Kernel` + Layer 1 `Product Extension Pack`、12 阶 OKLCH/APCA 自动调色、W3C DTCG 编译器、G1–G11 静态审计脚本、33 原语与空间共面/Top-Layer 惰性双铁律、零依赖 WebGL2 `liquid-glass` 资源）与浏览器实战门禁（`DESIGN.md` 双记录否决记忆、频率门控动效、去说明书文案纪律、文案翻倍 Break 压测、无代码盲审与三方案脱困）融为一体。

## 两种工作模式

- **Mode A · 单页构建 / 存量精修**：不强建跨产品重底座，直接用 `DESIGN.md` 记忆 + 细节红线 + 频率动效 + 浏览器 Break 压测做高完成度交付；
- **Mode B · 跨产品 Base-to-Soul 双层体系**：物理隔离通用底座与 6 维产品灵魂扩展包，配套 OKLCH 生成器、DTCG 编译器与隔离审计门禁。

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

主体底座与产品灵魂架构源自 `base-to-soul-ui`；`DESIGN.md` 双记录否决机制、频率门控动效、文案纪律、Break 压测与三方案脱困机制受 [sorrycc/skills](https://github.com/sorrycc/skills)（MIT License）中的 `frontend-rails` 启发并融合整合。

[MIT](../LICENSE) © 2026 dark

---
**Dark UI · 暗黑灵韵**
一底座守住工程物理，千产品长出专属灵魂。
[GitHub: darkmice/dark-skill-forge/dark-ui](https://github.com/darkmice/dark-skill-forge/tree/main/dark-ui)
—— dark
