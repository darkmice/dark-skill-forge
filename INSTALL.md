# Dark Skill Forge 安装说明书（面向 Agent 与用户）

本文件是 `dark-skill-forge` 的权威安装指南。无论你是人类用户，还是刚刚 `git clone` 本仓库并受托完成安装的 AI Agent，请严格按本说明书选择目标目录、建立软链并完成核验。

---

## 1. 核心安装铁律（Agent 必读）

1. **只建符号链接（Symlink），不要复制目录**：本仓库是唯一事实源（canonical source），软链后执行 `git pull` 即可同步所有更新。
2. **绝不静默覆盖冲突**：目标目录中若已存在同名普通目录、文件或指向其他路径的软链，**必须跳过并向用户报告**，不得擅自删除或覆盖（除非用户明确授权）。
3. **不要盲目往所有客户端目录重复安装**：默认只安装到当前客户端实际扫描的目录；除非用户明确要求，不要同时写入 `~/.claude/skills`、`~/.codex/skills` 等其他客户端目录。
4. **保留显式触发语义**：`dark-compass` 与 `dark-max` 属于显式触发技能，安装后仅在用户明确调用时生效，无需修改其触发配置。

---

## 2. 安装到哪里？（目标目录速查）

优先识别当前运行的 Agent 客户端，选择**唯一对应**的目标目录：

| 使用场景 / 客户端 | 推荐安装目录 | 说明 |
|---|---|---|
| **通用 Agent Skills 标准（默认推荐）**<br>Antigravity 及支持 `~/.agents/skills` 的客户端 | `~/.agents/skills/<skill-name>` | **首选默认目录**；多数现代多模型 Agent 均扫描此路径 |
| **Claude Code** | `~/.claude/skills/<skill-name>` | 仅当用户使用 Claude Code 且未统一指向 `~/.agents/skills` 时使用 |
| **Codex CLI** | `~/.codex/skills/<skill-name>` | 仅当用户使用 Codex CLI 且未统一指向 `~/.agents/skills` 时使用 |
| **Gemini CLI / 独立配置目录** | `~/.gemini/config/skills/<skill-name>` | 仅当客户端未扫描 `~/.agents/skills` 时使用 |
| **单项目局部安装（不污染全局）** | `<target-project>/.agents/skills/<skill-name>` | 仅对单个仓库生效（Claude Code 项目级为 `<target-project>/.claude/skills/`） |

> 若 Agent 无法确定用户想装到哪一个目录，优先检查 `~/.agents/skills` 是否已存在；若存在多个客户端目录且用户未说明，先用一句话向用户确认目标目录。

---

## 3. 可安装技能清单与推荐组合

本仓库当前包含 **12 个技能**（位于仓库根目录同名文件夹）：

| 技能名 | 分类 | 作用 |
|---|---|---|
| `dark-compass` | 核心三剑客 | 暗黑罗盘 · 显式会话主控：状态呈现与按需路由 |
| `dark-ccpm` | 核心三剑客 | 暗黑CCPM · 默认不升维的三级架构收敛（Tier 0/1/2）与第一性原理分析 |
| `dark-tribunal` | 核心三剑客 | 风险分级、按技术栈智能审计最佳实践、双轮对抗审查、集中修复与阶段末验证 |
| `dark-init` | 专项技能 | 暗黑启典 · 新旧项目规范初始化：技术栈考古、精炼 `AGENTS.md` + `REVIEW.md` 与可选机器硬护栏 |
| `dark-pulse` | 专项技能 | 暗黑脉诊 · 阶段中途轻量体检：并发 3 位独立只读审查官快检假闭环与 P0/P1 隐患 |
| `dark-max` | 专项技能（仅显式） | 第一性原理纠偏、隐式不变量证明/反例、零退化与数量级门槛 |
| `dark-ui` | 专项技能 | Web/UI 原创风格创作、工程物理门禁、频率动效、`DESIGN.md` 记忆与 Break 压测（Base 双层底座按需启用） |
| `dark-prune` | 专项技能 | 证据驱动减法工程（死代码 / 偶然复杂度 / 变异矩阵精简测试） |
| `dark-perf` | 专项技能 | 证据驱动性能工程（p99 硬标、火焰图/USE 剖析、10–100x 与防回归门禁） |
| `dark-eval` | 专项技能 | Skill 科学盲评与回归评测（A/A 噪声基线、跨家族裁判、95% CI） |
| `dark-deck` | 专项技能 | 全行业高阶 PPT 与提案引擎（双轨入口、审美翻译、Deck IR、连续性校验、O(1) 页码修补与 16:9 封装） |
| `dark-verify` | 专项技能 | 暗黑验环 · AI 验证闭环改造（脆测试换真实 E2E、冷/热工具链提速、属性/模糊测试与轻量 TLA+/QA 兜底） |

推荐安装组合：
- **全量安装（默认推荐）**：全部 12 个技能
- **最小核心三剑客**：`dark-compass,dark-ccpm,dark-tribunal`
- **日常开发立规 + 快检 + 裁决组合**：`dark-compass,dark-ccpm,dark-tribunal,dark-init,dark-pulse`
- **Web 全栈开发组合**：`dark-compass,dark-ccpm,dark-tribunal,dark-init,dark-pulse,dark-ui,dark-perf,dark-verify`

---

## 4. 一键脚本安装（推荐，macOS / Linux / Git Bash）

仓库内置了安全安装脚本 [scripts/install.sh](scripts/install.sh)（自动发现全部含 `SKILL.md` 的技能目录，默认不覆盖非本仓冲突项）。

### 第一步：先预检（Dry Run）

```bash
bash scripts/install.sh --dry-run
```

### 第二步：执行安装

```bash
# 1) 默认：安装全部 12 个技能到 ~/.agents/skills
bash scripts/install.sh

# 2) 仅安装指定技能（逗号分隔）
bash scripts/install.sh --skills dark-compass,dark-ccpm,dark-tribunal

# 3) 安装到指定客户端目录或项目级目录
bash scripts/install.sh --target ~/.claude/skills
bash scripts/install.sh --target /path/to/your-project/.agents/skills

# 4) 卸载（安全模式：仅删除指向本仓库的软链，绝不触碰其他技能）
bash scripts/install.sh --uninstall
```

---

## 5. 手动安装命令（不使用脚本时）

### macOS / Linux

在仓库根目录执行：

```bash
TARGET_DIR="${HOME}/.agents/skills"
mkdir -p "$TARGET_DIR"

for skill in dark-compass dark-ccpm dark-tribunal dark-init dark-pulse dark-max dark-ui dark-prune dark-perf dark-eval dark-deck dark-verify; do
  if [ -e "$TARGET_DIR/$skill" ] || [ -L "$TARGET_DIR/$skill" ]; then
    echo "SKIP (already exists): $TARGET_DIR/$skill"
  else
    ln -s "$PWD/$skill" "$TARGET_DIR/$skill"
    echo "LINKED: $TARGET_DIR/$skill -> $PWD/$skill"
  fi
done
```

### Windows（PowerShell，需开启开发者模式或管理员权限）

在仓库根目录执行：

```powershell
$TargetDir = Join-Path $HOME ".agents\skills"
New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null

$Skills = @("dark-compass","dark-ccpm","dark-tribunal","dark-init","dark-pulse","dark-max","dark-ui","dark-prune","dark-perf","dark-eval","dark-deck","dark-verify")
foreach ($s in $Skills) {
  $dest = Join-Path $TargetDir $s
  $src  = Join-Path (Get-Location) $s
  if (Test-Path $dest) {
    Write-Host "SKIP (already exists): $dest"
  } else {
    New-Item -ItemType SymbolicLink -Path $dest -Target $src | Out-Null
    Write-Host "LINKED: $dest -> $src"
  }
}
```

---

## 6. 安装后核验与生效（Agent 收口必做）

安装完成后，必须执行核验确认每个软链有效且 `SKILL.md` 可读：

```bash
bash scripts/install.sh --verify
```

或手动检查：

```bash
for skill in dark-compass dark-ccpm dark-tribunal dark-init dark-pulse dark-max dark-ui dark-prune dark-perf dark-eval dark-deck dark-verify; do
  p="${HOME}/.agents/skills/$skill"
  [ -L "$p" ] && [ -f "$p/SKILL.md" ] && echo "OK $skill -> $(readlink "$p")" || echo "MISSING/BROKEN $skill"
done
```

核验通过后告知用户：
1. 实际安装的目录路径与已链接的技能列表；
2. 是否有被跳过的冲突项及原因；
3. **需要新建会话或刷新当前 Agent 客户端**，新安装的技能才会被自动发现。

---

## 7. 更新与自检

后续更新只需在克隆目录拉取最新代码（软链自动生效，无需重装）：

```bash
git pull
python3 scripts/validate.py
```

若仓库新增了 Skill 目录，再运行一次 `bash scripts/install.sh` 即可自动补齐新增软链。
