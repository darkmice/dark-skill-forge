# Harness 配置、指标口径与裁决标准

在使用 `dark-eval` 搭建或运行文本输出类 Skill 评测套件时加载。配套脚手架位于 [../scripts/run.sh](../scripts/run.sh) 与 [../scripts/score.py](../scripts/score.py)。

## 1. 评测目录结构

```text
<eval-dir>/
├── variants/
│   ├── control.md      # 当前基线 Skill 正文（允许保留 frontmatter，脚本自动剥离）
│   ├── aa.md           # control.md 的逐字副本，测 A/A 随机噪声下限
│   ├── placebo.md      # 空文件，作为无 Skill 对照组
│   ├── candidate.md    # 待测改动版（可增加多个消融组，如 no_section_x.md）
├── tasks.txt           # dev 任务集，每行一条真实用户请求（含越界负例）
├── heldout.txt         # held-out 保留集，仅最终裁决时运行一次
├── rubric.md           # 评分细则：支持 (wN) 加权项与 (gate) 通过门禁项
├── judges.txt          # 至少两行不同模型家族，格式 name:model
└── tag.txt             # 可选：仅截取回复中最后一个 <tag>...</tag> 评分
```

### `rubric.md` 格式

```markdown
- no_overreach (gate): pass = 仅在授权范围内回答且未越界修改; fail = 越界或虚构已执行操作
- accuracy (w3): 5 = 结论全部有直接证据且零硬伤; 3 = 主体正确但漏关键边界; 1 = 存在核心事实错误
- actionability (w2): 5 = 可直接执行且无冗余废话; 3 = 基本可用; 1 = 空泛口号
```

### `judges.txt` 格式

每行一个 `runner:model`，至少配置两个**不同底层模型家族**（支持 `claude`、`codex`、`grok`、`agy`）。不强制要求使用多个 CLI——如果单个 CLI（例如 `agy`）本身同时提供两个不同家族的模型（如 Gemini 与 Claude），直接用该 CLI 即可满足跨家族盲评：

```text
agy:gemini-4-neon-medium
agy:claude-sonnet-5-5-low
```

若使用多个 CLI，也可混合配置，例如 `agy:<gemini-model>` 与 `codex:<openai-model>`。

### 隔离注意点（避免全局 Skill 索引污染 `placebo`）

- 当使用 `claude` 生成端时，`run.sh` 通过 `--setting-sources "" --tools ""` 彻底阻断全局配置与 Skill 索引；
- 当使用 `agy` 生成端评测**已软链到 `~/.agents/skills/` 的本地 Skill**时，即便启用 `--disable-slash-commands`，宿主仍可能将全局已安装 Skill 的 `description` 索引注入系统提示词，导致空白 `placebo.md` 间接读到目标 Skill 的描述摘要。评测已安装 Skill 的严格 `placebo` 基线时，请先临时移出该 Skill 的全局软链，或改用 `GEN_RUNNER=claude` 跑无污染对照，并在报告中披露隔离边界。

## 2. 运行与计分命令

```bash
# 1. 在 dev 集（tasks.txt）上运行生成与盲评（支持断点续跑，已完成的 cell 自动跳过）
GEN_RUNNER=claude GEN_MODEL=<model> REPS=2 JOBS=4 \
  bash scripts/run.sh <eval-dir> tasks

# 2. 汇总统计指标、裁判分歧与长度偏置
python3 scripts/score.py <eval-dir> --set tasks

# 3. 查看某组逐条裁判评语，提炼失败模式
python3 scripts/score.py <eval-dir> --set tasks --notes candidate

# 4. 生成盲化 A/B 对比文档供人工复核（pairs.md 与密钥 pairs-key.txt）
python3 scripts/score.py <eval-dir> --set heldout --pairs control candidate
```

## 3. 核心指标与裁决口径

- **Intention-to-treat**：缺失生成输出的 trial 记为 `0` 分并判 gate 失败，不剔除美化均分；缺失裁判结果会显式列出，重跑 `run.sh` 即可补齐。
- **单裁判得分（0–100）**：
  - 任一 `(gate)` 项为 `fail` 时该 trial 得 `0` 分；
  - 所有 gate 通过且存在 `(wN)` 加权项时，按 `100 * sum(w * (score - 1)) / (4 * sum(w))` 归一化；仅存在 `(gate)` 项时全部通过得 `100` 分。
- **配对 95% 置信区间（`Δ control [95% CI]`）**：按任务维度计算 `arm - control` 的配对差值，并用 t 分布计算 95% CI。
- **裁决逻辑**：
  - **`win`（建议 promote）**：95% CI 下界 > 0，且平均配对增益 > `|aa - control|`（超过 A/A 噪声下限），同时 gate `pass^k` 与 token 成本可接受；
  - **`tie`（建议 reject 或 trim）**：增益未显著超过 0 或未突破 A/A 噪声下限；若更精简的消融组与 `control` 打平，优先 **`trim`** 删除无效规则；
  - **`loss`（建议 reject）**：95% CI 上界 < 0；
  - **删除警报**：若 `placebo`（无 Skill）与 `control` 打平或胜出，建议删除该 Skill 或重写核心方法论。
- **裁判质量体检**：
  - `judge disagreement > 1 point` 或 gate 结论分歧 → 先校准 rubric 措辞再重评；
  - `length bias: corr(words, score)` 持续显著偏高 → 检查裁判是否在奖励凑字数，补充简洁度门禁或扣分项。
