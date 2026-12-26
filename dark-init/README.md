# Dark Init

**Dark Init（暗黑启典）**是 Dark Skill Forge 中的项目规范初始化与存量收编 Skill：在写业务代码或持续迭代之前，先基于仓库真实技术栈与版本做好事实考古，为新项目（0→1）或已有项目（Brownfield）建立高信噪比、可机审、与 [Dark Tribunal](../dark-tribunal/SKILL.md) 严丝合缝闭环的工程规范底座。

## 解决什么问题

- 防止 AI 与团队成员在不同会话里各写各的，把新项目或存量项目写成“功能能跑但违背框架范式”的屎山；
- 解决“每次都要靠事后 Code Review 返工”的高摩擦问题，把框架最佳实践前置到仓库级 `AGENTS.md` 与 `REVIEW.md`；
- 拒绝生成 500 行“代码要清晰、变量要有意义”的废话文档：坚持**机器护栏优先**，文档只沉淀 linter 拦不住但 AI 容易写歪的架构边界与语言/框架红线；
- 保护存量项目不被“外来教条”卡死：先做四步事实考古、增量保留已有规范，并显式限定存量债隔离边界（只约束新增与本次改动）。

## 与套件的协作关系

```text
Dark Init（事前立规：0→1 或存量考古）
  ├─ 落地精炼 AGENTS.md（技术栈锚点、架构分层、框架铁律、真实验证命令）
  ├─ 落地声明式 REVIEW.md（合入默认分支后，直接被 Dark Tribunal 采信）
  └─ 输出可选机器硬护栏提案（ESLint/Biome、tsconfig strict、ruff、golangci-lint、clippy、clang-tidy、luacheck、SwiftLint 等）
        ↓
Dark Tribunal（日常实施与双轮裁决：优先执行项目 AGENTS.md / REVIEW.md + 按需加载语言栈包兜底）
```

- 通用多语言/多框架的最佳实践权威保留在 [Dark Tribunal](../dark-tribunal/references/language-framework-idioms.md) 及其按需栈包中；`dark-init` 负责**按当前项目裁剪出 5–12 条专属铁律**，不复制整本百科全书进业务仓；
- 涉及前端视觉设计系统与审美记忆时，联动 [Dark UI](../dark-ui/SKILL.md) 维护 `DESIGN.md`，职责清晰不重叠。

## 安装与触发

本 Skill 的维护源是 [Dark Skill Forge](https://github.com/darkmice/dark-skill-forge)。安装方式见 [INSTALL.md](../INSTALL.md)：

```bash
bash scripts/install.sh --skills dark-init
```

安装后刷新会话，可通过以下表达触发：

- 「用 `/dark-init` 初始化这个项目的框架规范和 `REVIEW.md`」
- 「用暗黑启典给这个存量仓库做事实考古并增量补齐 `AGENTS.md`」
- 「用 `dark-init` 评估这个多语言 Monorepo 缺哪些框架最佳实践护栏（只读）」

## 目录结构

```text
dark-init/
├── README.md
├── SKILL.md
├── agents/
│   └── openai.yaml
└── references/
    ├── stack-archaeology.md
    ├── rule-synthesis.md
    └── behavior-cases.md
```

- [SKILL.md](SKILL.md)：核心公理、新旧双轨模式、执行流水线、授权边界与完成门槛；
- [agents/openai.yaml](agents/openai.yaml)：OpenAI/Codex 展示与默认提示投影；
- [references/stack-archaeology.md](references/stack-archaeology.md)：新项目对齐、存量四步事实考古、多语言 Monorepo 分域与已有规范增量合并协议；
- [references/rule-synthesis.md](references/rule-synthesis.md)：反废话删减检验、`AGENTS.md`/`REVIEW.md` 精炼模板与全语言机器硬护栏对照表；
- [references/behavior-cases.md](references/behavior-cases.md)：维护与评测 Dark Init 的行为验收场景。

## License

[MIT](../LICENSE) © 2026 dark

---
**Dark Init · 暗黑启典**

先立经得起机审与时间考验的规矩，再写第一行代码。

[GitHub: darkmice/dark-skill-forge/dark-init](https://github.com/darkmice/dark-skill-forge/tree/main/dark-init)

—— dark
