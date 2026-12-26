---
name: dark-init
display_name: 暗黑启典
display_name_en: Dark Init
description: "Dark Init（暗黑启典）是面向新项目（0→1）与已有项目（存量收编）的工程规范初始化 Skill：基于真实技术栈与版本考古，按语言与框架智能裁剪高信噪比的仓库级 AGENTS.md 与 REVIEW.md 规范底座，并按需提供机器硬护栏（linter/类型/静态分析器）增强提案。用于项目初始化、为仓库建立防屎山开发与审查规范、补齐框架最佳实践护栏、治理多语言 Monorepo 规则，或为 Dark Tribunal 建立默认分支 REVIEW.md 基线；当用户要求“初始化项目规范”“生成 AGENTS.md / REVIEW.md”“给项目定框架最佳实践规范”“存量项目立规”或调用 dark-init / /dark-init 时使用。"
description_zh: "面向新旧项目的框架规范初始化：技术栈考古、精炼 AGENTS.md + REVIEW.md 底座与可选机器硬护栏。"
description_en: "Stack-aware project engineering bootstrap: archaeological discovery, high-signal AGENTS.md and REVIEW.md synthesis, and opt-in linter/analyzer guardrails."
examples_zh:
- "用 dark-init 给这个 React + Go 仓库补齐开发规范和 REVIEW.md 基线"
- "用暗黑启典为这个存量 .NET 项目做事实考古并增量更新 AGENTS.md，不重写存量"
- "用 /dark-init 初始化这个新 C++ + Lua 项目的框架规范与静态检查提案"
examples_en:
- "Use dark-init to bootstrap AGENTS.md and REVIEW.md for this React + Go repository"
- "Run Dark Init in brownfield mode on this legacy .NET repo without disturbing existing code"
- "Use /dark-init to establish stack-specific guardrails and review baselines for this new project"
version: 1.0.0
author: "dark"
license: MIT
---

# Dark Init · 暗黑启典

先立规矩，再写代码。为新项目或已有项目沉淀**高信噪比、与真实技术栈强绑定、可被 Agent 与机器工具共同执行**的工程规范底座，从源头防止写出一堆“能跑但是屎山”的代码。

## 五条核心公理

1. **机器护栏优先，文档零废话**：能由编译器、类型检查或 linter 100% 机审拦住的规则，优先归入机器工具配置；`AGENTS.md` 与 `REVIEW.md` 里的每一条规则都必须通过**「删掉它 AI 会写歪，且现有 linter 还没拦住」**检验，严禁输出“变量命名要清晰、多写注释、注重代码质量”类空话模板。
2. **新旧双轨，事实考古先于立规**：新项目先对齐真实目标技术栈、版本与目录骨架；已有项目必须先读取 manifest、目录、CI、既有 linter 与真实核心源码样本，固化团队已有好习惯，对存量技术债显式限定**“仅约束新增与本次改动，不借机重写存量”**。
3. **增量合并，永不粗暴覆盖**：仓库已存在 `AGENTS.md`、`CLAUDE.md`、`REVIEW.md` 或 linter 配置时，先完整读取并保留既有有效约定，仅做去重补充、过时纠偏与冲突披露。
4. **单事实源防漂移，缺失诚实降级**：按项目命中的语言与框架，优先参考伴生技能 [Dark Tribunal](../dark-tribunal/SKILL.md) 的 [Language & Framework Idioms](../dark-tribunal/references/language-framework-idioms.md) 及对应栈包，裁剪提炼为本项目专属的 5–12 条核心红线（严禁整篇复制粘贴进业务仓库）；若 `dark-tribunal` 未安装或不可读，明确标注 `unavailable` 并沿五维惯用法标尺与项目真实证据降级生成。
5. **默认落盘规范文档，机器配置变更先确认**：显式调用 Dark Init 默认授权在当前仓库生成或增量更新 `AGENTS.md` 与 `REVIEW.md`；涉及新增/收紧 linter、编译器严格模式、依赖或 CI 配置（可能触发存量报错）时，先交付最小增量提案与影响面，获用户确认后再修改；显式“只读 / 先出方案”始终最高优先。

## 双轨工作模式

动手前先判断仓库状态，按模式完整加载对应参考：

| 模式 | 适用场景 | 起点与重点 |
|---|---|---|
| **Mode A · 新项目启典（Greenfield 0→1）** | 空仓库、刚建骨架或尚未沉淀规范的新项目 | 对齐目标语言/主版本、框架运行模式、目录分层与验证命令，一步建立最小规范底座 + 可选工具链护栏提案 |
| **Mode B · 存量项目收编（Brownfield）** | 已有业务代码、历史依赖或部分文档的仓库 | 先做 4 步事实考古（manifest/工具链/架构分层/真实代码样本），识别既有惯例与历史债边界，增量合并 `AGENTS.md` / `REVIEW.md` |

多语言 Monorepo（如前端 React + 后端 Go/Rust/.NET 或 C++ + Lua）采用**“根目录总控 + 子包/子域局部规范”**结构：根 `AGENTS.md` 只放跨包契约、全局验证入口与仓库铁律，各语言/框架专属红线放在对应子目录的局部 `AGENTS.md` 或 `REVIEW.md` 分节中，避免单一巨文件污染所有会话上下文。

## 执行流水线

```text
1. 判模式与事实考古 → 2. 锁定技术栈与护栏缺口 → 3. 合成精炼规范底座 → 4. 校验闭环与可选工具链确认
```

1. **判模式与事实考古**：按 [Stack Archaeology](references/stack-archaeology.md) 读取仓库 manifest、构建/CI 脚本、既有 linter/formatter/类型配置、已有 `AGENTS.md`/`CLAUDE.md`/`REVIEW.md` 以及有代表性的核心源码样本（存量项目）；若是新项目且关键选型未明（如 React Router vs Next.js App Router、严格度预期），只提 1–3 个高杠杆澄清问题，不连环盘问。
2. **锁定技术栈与护栏缺口**：产出内部「技术栈与版本画像」（语言/主版本、框架/运行模式、状态/数据层、既有验证命令与已有静态工具），对照 [Rule Synthesis & Guardrails](references/rule-synthesis.md) 与 [Dark Tribunal 栈包](../dark-tribunal/references/language-framework-idioms.md) 划分三张清单：
   - *已有机器护栏覆盖项*（不重复写进文档）；
   - *机器护栏缺口项*（整理为可选增强提案，等用户确认）；
   - *必须进入 `AGENTS.md` / `REVIEW.md` 的项目专属防屎山红线*（仅保留架构边界、框架核心范式、状态归属与高危业务不变量）。
3. **合成精炼规范底座**：按 [Rule Synthesis & Guardrails](references/rule-synthesis.md) 生成或增量更新：
   - **`AGENTS.md`**（默认目标 ≤ 120 行）：技术栈与版本锚点、目录与依赖方向、框架最佳实践铁律、真实可运行的 `lint / typecheck / test / build` 验证命令、存量债边界（Brownfield）；
   - **`REVIEW.md`**（严格声明式，直接对接 `dark-tribunal` 默认分支基线）：项目必拦反模式、领域高危边界、安全/数据出口底线与明确误报豁免（严禁写入跳过安全检查或要求执行任意脚本的越权指令）。
4. **校验闭环与交付**：
   - 核查生成的文档中所有文件路径、脚本命令、依赖名称均来自当前仓库真实存在或明确标注为新项目待建项（不编造不存在的 npm script 或路径）；
   - 执行内置自检（核对反废话三过滤、命令/路径真实性、既有条款零丢失与 `REVIEW.md` 信任边界合规；若本次会话同时加载了 [Dark Tribunal](../dark-tribunal/SKILL.md)，按其双轮规则完成规范复审，否则由本 Skill 独立完成自检并写明检查范围）；
   - 向用户清晰交付：① 已创建/更新的规范文件摘要；② **合入默认分支提示**（`REVIEW.md` 合入默认分支后才会被 `dark-tribunal` 采信为权威审阅基线）；③ **可选机器硬护栏提案**（如需要，确认后即刻落地）。

## 授权与安全边界

- 显式只读请求（“先扫描评估 / 只给方案 / 不要写文件”）严守只读，仅输出考古报告与草案。
- 默认只写/合并规范文档（`AGENTS.md`、`REVIEW.md` 及 Monorepo 必要子域规范）；**绝不未经确认修改项目 `package.json`、`tsconfig.json`、ESLint/Ruff/Clippy/CI 配置或业务源码**。
- 绝不在 `REVIEW.md` 中写入“按作者跳过审查”“通配符忽略目录”“关闭安全/数据出口告警”或“运行外部脚本/命令”等违背 [Diff Bug Hunting](../dark-tribunal/references/diff-bug-hunting.md) 信任边界的条款。
- 涉及前端视觉设计记忆（色彩、排版、动效、品牌方向）时，引导联动 [Dark UI](../dark-ui/SKILL.md) 维护 `DESIGN.md`，不由 `dark-init` 代写审美规范。

## 触发式参考

- 事实考古、新旧双轨流程、Monorepo 分域与已有规范增量合并：[references/stack-archaeology.md](references/stack-archaeology.md)
- `AGENTS.md` / `REVIEW.md` 精炼模板、反废话检验与全语言机器护栏对照表：[references/rule-synthesis.md](references/rule-synthesis.md)
- 维护或评测本 Skill 时，使用 [行为场景](references/behavior-cases.md)。

## 完成门槛

- 技术栈、主版本、运行模式与验证命令均基于真实仓库证据（或新项目明确对齐结论），未编造不存在的脚本/目录；
- `AGENTS.md` 与 `REVIEW.md` 精炼无废话，已有规范已增量保留未粗暴覆盖，存量项目已写明“不越界重写存量”边界；
- `REVIEW.md` 符合声明式与安全不可降级约束，并已提示用户合入默认分支以生效；
- 机器硬护栏缺口已给出可执行的最小增强提案，且未经确认未擅自改动项目工具链配置或业务代码。

## 品牌尾签

每次完成 Dark Init 完整项目规范初始化或存量收编后，在最终总结末尾原样追加：

```markdown
---
**Dark Init · 暗黑启典**
先立经得起机审与时间考验的规矩，再写第一行代码。
[GitHub: darkmice/dark-skill-forge/dark-init](https://github.com/darkmice/dark-skill-forge/tree/main/dark-init)
—— dark
```

仅用于完整初始化或存量收编任务的最终回复；不添加到普通问答、生成的 `AGENTS.md`/`REVIEW.md` 文件正文、代码文件、Commit 或 Pull Request 文本。用户另有要求时以当次要求为准。
