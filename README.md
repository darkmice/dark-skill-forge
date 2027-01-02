# Dark Skill Forge

**Dark Skill Forge（暗黑技能熔炉）**是 dark 的 Agent Skills 规范仓库，也是后续新 Skill 的统一事实源。

仓库首先收录一套可以组合使用的“三剑客”：Dark Compass（暗黑罗盘）负责会话主控和注意力友好呈现，Dark CCPM（暗黑CCPM）负责复杂问题的规范内核与多投影设计，Dark Tribunal（暗黑裁决庭）负责风险分级、对抗审查和审核后的阶段末集中验证。

## 三剑客

| Skill | 定位 | 触发边界 |
|---|---|---|
| [Dark Compass](dark-compass/README.md) | 会话入口、任务状态与低摩擦呈现 | 用户显式启用后持续生效，并按任务条件路由另外两个 Skill |
| [Dark CCPM](dark-ccpm/README.md) | 规范内核、责任边界、不变量与 Projection | 跨页面、服务、协议或角色存在重复语义和事实源漂移时使用 |
| [Dark Tribunal](dark-tribunal/README.md) | 实施、风险分级、双轮对抗审查与验证 | 功能、修复、重构、行为变化、审查及发布前验收时使用 |

组合顺序：

```text
Dark Compass（会话主控）
├─ 简单任务 ───────────────→ 直接执行并清晰呈现
├─ 跨端或事实源不清 ───────→ Dark CCPM
├─ 实施、修复或审查 ───────→ Dark Tribunal
└─ 两者同时命中 ───────────→ Dark CCPM 定结构 → 实施 → Dark Tribunal 审核/集中修复 → 阶段末集中验证 → Dark Compass 呈现
```

自动路由只选择工作方法，不扩大用户目标、任务范围、写入权限或外部操作授权。

三项同时工作时，Dark CCPM 用稳定 ID 交接内核、不变量、Projection、未知项与阶段验证矩阵，Dark Tribunal 引用这些 ID 建立审查覆盖和验证单元，Dark Compass 只呈现状态。三者不复制业务事实，也不合并用途不同的账本。

代码任务先定义可交付阶段与验证矩阵，但不在每个文件或小修复后反复运行 test、check、lint、typecheck、build 或 E2E。当前阶段实现与 Dark Tribunal 审核/集中修复关闭后，再由 Dark Tribunal 统一执行阶段末验证；失败项批量修复、关闭审查后定向重验。

## 专项工程技能

在三剑客之外，仓库补充九项正交的证据驱动专项技能，与 Dark Tribunal 和 Dark CCPM 协同工作而不复制彼此职责：

| Skill | 定位 | 触发边界 |
|---|---|---|
| [Dark Init](dark-init/README.md) | 项目规范初始化与存量收编：技术栈考古、精炼 `AGENTS.md` + `REVIEW.md` 底座与可选机器硬护栏提案 | 新项目（0→1）立规、已有项目补齐框架最佳实践规范或为 Dark Tribunal 建立默认分支审阅基线时使用 |
| [Dark Pulse](dark-pulse/README.md) | 阶段中途轻量体检：3 席并发独立只读审查官快检（安全与纸面不变量、用户/调用方体验、第一性原理架构），汇总 P0/P1/P2 手术单并按授权收口 | 开发阶段中途防跑偏、打穿假闭环、帮老板快速挑刺时使用（发布终审与高危变更仍升级 Dark Tribunal） |
| [Dark Max](dark-max/README.md) | 显式极致引擎：第一性原理纠偏真需求、揪出现有缺陷、证明或证伪隐式不变量、数量级门槛与硬证明 | **仅显式调用** `/dark-max` 时启用，用于重塑高标准任务书或拒绝补丁的深度攻关 |
| [Dark UI](dark-ui/README.md) | Web/UI 原创风格创作、工程物理底线与实战压测门禁；Base 双层底座按需显式启用 | 创造项目专属落地页/产品 UI、精修存量交互与排版、或显式搭建跨产品 Base 设计系统时使用 |
| [Dark Prune](dark-prune/README.md) | 减法工程：死代码清理、偶然复杂度压缩与冗余测试裁剪 | 需要系统删死代码、压平过度抽象/AI 噪音或用变异杀伤矩阵精简测试套件时使用 |
| [Dark Perf](dark-perf/README.md) | 性能工程：p99 用户路径硬标、火焰图剖析、数量级提速与防回归门禁 | 需要优化冷启动、帧预算、交互延迟、大输入缩放或空闲资源占用时使用 |
| [Dark Eval](dark-eval/README.md) | 元技能评测：隔离盲跑、A/A 噪声基线、跨模型家族裁判与 95% CI 裁决 | 需要科学验证某个 Skill 及其改动是否真正有效，决定上线、精简或删除时使用 |
| [Dark Deck](dark-deck/README.md) | 通用提案引擎：0→1/0.5→1 双轨入口、审美翻译消解词穷、Deck IR 与跨页连续性守护、O(1) 页码修补与多后端 16:9 封装 | 需要跨行业制作或拆解升级 PPT/汇报/路演/方案书时使用（Web/UI 交互界面改用 Dark UI） |
| [Dark Verify](dark-verify/README.md) | AI 验证闭环改造：测试除草换真实 E2E、检查/测试冷热提速、属性/模糊测试与轻量 TLA+/QA 兜底 | 需要优化慢检查与脆测试、补齐 fast-check/Go fuzz 属性测试、用 TLA+ 验并发竞态或搭建分级自动 QA 闭环时使用 |

## 仓库约定

- 每个 Skill 位于仓库根目录下的独立同名目录；
- `SKILL.md` 是该 Skill 的规范入口，条件性细节放入 `references/`；
- `agents/` 只存放不同 Agent 客户端的发现或调用投影；
- 本仓库是持续维护的 canonical source，已存在的独立仓库作为发行镜像保留；
- 新 Skill 必须先完成差异化复审，再在阶段末运行 `python3 scripts/validate.py` 完成结构/链接/脚本校验与行为场景验证，才可称为可用。

具体维护规则见 [AGENTS.md](AGENTS.md)，完整安装说明（含各 Agent 客户端目录对照、安全安装脚本与验证命令）见 [INSTALL.md](INSTALL.md)。

## 全局安装

完整安装指南（含 Antigravity / Claude Code / Codex / Gemini / 项目级目录对照、Windows 命令与冲突处理规则）请阅读 **[INSTALL.md](INSTALL.md)**。

快速一键安装（默认软链全部 12 个技能到 `~/.agents/skills`，不覆盖已有冲突项）：

```bash
git clone https://github.com/darkmice/dark-skill-forge.git
cd dark-skill-forge
bash scripts/install.sh --dry-run
bash scripts/install.sh
bash scripts/install.sh --verify
```

如需指定目录或只装部分技能：

```bash
bash scripts/install.sh --skills dark-compass,dark-ccpm,dark-tribunal
bash scripts/install.sh --target ~/.claude/skills
```

已存在同名文件或目录时，脚本会自动跳过并提示冲突，不会直接覆盖。客户端必须支持 Agent Skills 或扫描对应目标目录；安装后通常需要新建或刷新会话。

## 新增 Skill

1. 在仓库根目录创建与 Skill 名称一致的目录；
2. 使用 Skill Creator 建立最小入口和必要投影；
3. 根据任务复杂度使用 Dark CCPM 规范结构，并用 Dark Tribunal 审查行为变化；
4. 验证后提交到本仓库，再从全局发现目录建立链接。

## License

[MIT](LICENSE) © 2026 dark

---
**Dark Skill Forge · 暗黑技能熔炉**
把判断锻造成规范，把规范熔炼成可验证的交付。
[GitHub: darkmice/dark-skill-forge](https://github.com/darkmice/dark-skill-forge)
—— dark
