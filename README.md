# Dark Skill Forge

**Dark Skill Forge（暗黑技能熔炉）**是 dark 的 Agent Skills 规范仓库，也是后续新 Skill 的统一事实源。

仓库首先收录一套可以组合使用的“三剑客”：Focus Compass 负责会话主控和注意力友好呈现，CCPM 负责复杂问题的规范内核与多投影设计，Dark Tribunal 负责风险分级、对抗审查和审核后的阶段末集中验证。

## 三剑客

| Skill | 定位 | 触发边界 |
|---|---|---|
| [Focus Compass](focus-compass/README.md) | 会话入口、任务状态与低摩擦呈现 | 用户显式启用后持续生效，并按任务条件路由另外两个 Skill |
| [CCPM](ccpm/README.md) | 规范内核、责任边界、不变量与 Projection | 跨页面、服务、协议或角色存在重复语义和事实源漂移时使用 |
| [Dark Tribunal](dark-tribunal/README.md) | 实施、风险分级、双轮对抗审查与验证 | 功能、修复、重构、行为变化、审查及发布前验收时使用 |

组合顺序：

```text
Focus Compass（会话主控）
├─ 简单任务 ───────────────→ 直接执行并清晰呈现
├─ 跨端或事实源不清 ───────→ CCPM
├─ 实施、修复或审查 ───────→ Dark Tribunal
└─ 两者同时命中 ───────────→ CCPM 定结构 → 实施 → Dark Tribunal 审核/集中修复 → 阶段末集中验证 → Focus Compass 呈现
```

自动路由只选择工作方法，不扩大用户目标、任务范围、写入权限或外部操作授权。

三项同时工作时，CCPM 用稳定 ID 交接内核、不变量、Projection、未知项与阶段验证矩阵，Dark Tribunal 引用这些 ID 建立审查覆盖和验证单元，Focus Compass 只呈现状态。三者不复制业务事实，也不合并用途不同的账本。

代码任务先定义可交付阶段与验证矩阵，但不在每个文件或小修复后反复运行 test、check、lint、typecheck、build 或 E2E。当前阶段实现与 Dark Tribunal 审核/集中修复关闭后，再由 Dark Tribunal 统一执行阶段末验证；失败项批量修复、关闭审查后定向重验。

## 专项工程技能

在三剑客之外，仓库补充五项正交的证据驱动专项技能，与 Dark Tribunal 和 CCPM 协同工作而不复制彼此职责：

| Skill | 定位 | 触发边界 |
|---|---|---|
| [Dark Max](dark-max/README.md) | 显式极致引擎：第一性原理纠偏真需求、揪出现有缺陷、证明或证伪隐式不变量、数量级门槛与硬证明 | **仅显式调用** `/dark-max` 时启用，用于重塑高标准任务书或拒绝补丁的深度攻关 |
| [Dark UI](dark-ui/README.md) | Web/UI 双层架构与实战门禁：Base 底座 + 6 维产品灵魂、OKLCH/APCA、频率动效、`DESIGN.md` 记忆与 Break 压测 | 构建/精修 Web 页面、搭建跨产品 Base 设计系统或消除 AI 模板换皮味时使用 |
| [Dark Prune](dark-prune/README.md) | 减法工程：死代码清理、偶然复杂度压缩与冗余测试裁剪 | 需要系统删死代码、压平过度抽象/AI 噪音或用变异杀伤矩阵精简测试套件时使用 |
| [Dark Perf](dark-perf/README.md) | 性能工程：p99 用户路径硬标、火焰图剖析、数量级提速与防回归门禁 | 需要优化冷启动、帧预算、交互延迟、大输入缩放或空闲资源占用时使用 |
| [Dark Eval](dark-eval/README.md) | 元技能评测：隔离盲跑、A/A 噪声基线、跨模型家族裁判与 95% CI 裁决 | 需要科学验证某个 Skill 及其改动是否真正有效，决定上线、精简或删除时使用 |

## 仓库约定

- 每个 Skill 位于仓库根目录下的独立同名目录；
- `SKILL.md` 是该 Skill 的规范入口，条件性细节放入 `references/`；
- `agents/` 只存放不同 Agent 客户端的发现或调用投影；
- 本仓库是持续维护的 canonical source，已存在的独立仓库作为发行镜像保留；
- 新 Skill 必须先完成差异化复审，再在阶段末运行 `python3 scripts/validate.py` 完成结构/链接/脚本校验与行为场景验证，才可称为可用。

具体维护规则见 [AGENTS.md](AGENTS.md)。

## 全局安装

将仓库克隆到稳定目录：

```bash
git clone https://github.com/darkmice/dark-skill-forge.git
cd dark-skill-forge
```

把需要的 Skill 链接到 Agent Skills 全局发现目录：

```bash
mkdir -p ~/.agents/skills
ln -s "$PWD/focus-compass" ~/.agents/skills/focus-compass
ln -s "$PWD/ccpm" ~/.agents/skills/ccpm
ln -s "$PWD/dark-tribunal" ~/.agents/skills/dark-tribunal
ln -s "$PWD/dark-max" ~/.agents/skills/dark-max
ln -s "$PWD/dark-ui" ~/.agents/skills/dark-ui
ln -s "$PWD/dark-prune" ~/.agents/skills/dark-prune
ln -s "$PWD/dark-perf" ~/.agents/skills/dark-perf
ln -s "$PWD/dark-eval" ~/.agents/skills/dark-eval
```

已存在同名文件或目录时，先确认它的真实来源与改动，不要直接覆盖。客户端必须支持 Agent Skills 或扫描 `~/.agents/skills`；安装后通常需要新建或刷新会话。

## 新增 Skill

1. 在仓库根目录创建与 Skill 名称一致的目录；
2. 使用 Skill Creator 建立最小入口和必要投影；
3. 根据任务复杂度使用 CCPM 规范结构，并用 Dark Tribunal 审查行为变化；
4. 验证后提交到本仓库，再从全局发现目录建立链接。

## License

[MIT](LICENSE) © 2026 dark

---
**Dark Skill Forge · 暗黑技能熔炉**
把判断锻造成规范，把规范熔炼成可验证的交付。
[GitHub: darkmice/dark-skill-forge](https://github.com/darkmice/dark-skill-forge)
—— dark
