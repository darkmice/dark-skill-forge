# Dark Pulse · 暗黑脉诊

**Dark Pulse（暗黑脉诊）**是 Dark Skill Forge 中的**轻量级阶段中途审查 Skill**：在每个半成品阶段收口、继续推进下一阶段之前，用极低仪式感的 3 步闭环快速排雷——并行派出 3 位彼此独立、互不串供的只读审查官（只讲精确行号与反例），打穿假闭环、体验断层与假重构，去重合并为 P0/P1/P2 手术单并按授权收口。

## 与 Dark Tribunal 的分工

```text
开发阶段中途 ──→ Dark Pulse（暗黑脉诊）
  • 3 步轻闭环、无重账本、无强制双轮
  • 3 席并发只读挑刺 → 手术单 → 明确授权时修 P0+P1 + 按需反例测试 + 定向验证
  • 绿灯后继续狂奔下一阶段

里程碑收官 / 发版 / 高危变更 ──→ Dark Tribunal（暗黑裁决庭）
  • 项目属性账本、技术栈画像、双轮差异化反证 + 关闭轮
  • 鉴权、隐私、资金、迁移、并发、破坏性操作、跨系统契约、敏感外发及有副作用 LLM/Agent/MCP 工具调用等强制 Strict 终审（完整边界以 SKILL.md 与 dark-tribunal 为准）
```

`dark-pulse` 是**推进过程中的快检探脉**，绝不替代 `dark-tribunal` 的正式终审裁决。

## 核心亮点

- **席位 1 · 安全、并发与边界红队**：专挖越权/IDOR、竞态、数据泄漏、被删守卫/弱化测试，以及**纸面不变量**（写了函数/单测但生产热路径没接通或有旁路）；
- **席位 2 · 体验现实检验官（自适应双模）**：有 UI/CLI 时站在完全不懂技术的真实用户/老板立场挖断层、黑话与状态泄漏；纯后端/API/配置改动自动切换为调用方体验与可观测性审查；混合改动附加另一模式核心项；
- **席位 3 · 第一性原理架构审评官**：专拷问阳奉阴违（喊重构实则打补丁）、分裂重复路径、宣称闭环却零调用方的孤岛代码与性能微基准偷换概念，只收敛 2–3 个本质点（默认作 P2 建议不扩面）；
- **诚实降级、硬灯号与老板视角汇报**：无并发 subagent、席位未完成或伴随依赖缺失时如实降级并禁发假绿灯；汇报直白清晰，隐藏内部噪音。

## 安装与触发

本 Skill 的维护源是 [Dark Skill Forge](https://github.com/darkmice/dark-skill-forge)。安装方式见 [INSTALL.md](../INSTALL.md)：

```bash
bash scripts/install.sh --skills dark-pulse
```

安装后刷新会话，可通过以下表达触发：

- 「用 `/dark-pulse` 给刚写完的这一阶段做体检，并修完确认的 P0/P1」
- 「用暗黑脉诊并行三视角挑刺当前 diff（只读，不要改代码）」
- 「推进下一阶段前，帮不懂技术的老板把把脉防假闭环」

## 目录结构

```text
dark-pulse/
├── README.md
├── SKILL.md
├── agents/
│   └── openai.yaml
└── references/
    ├── seat-prompts.md
    └── behavior-cases.md
```

- [SKILL.md](SKILL.md)：分层边界、3 步极轻工作流、硬灯号状态机、授权与验证边界、老板视角汇报纪律；
- [agents/openai.yaml](agents/openai.yaml)：OpenAI/Codex 展示与默认提示投影；
- [references/seat-prompts.md](references/seat-prompts.md)：3 席正交只读 subagent 派发模板（含 2A/2B 双模切换与单 Agent 诚实降级协议）；
- [references/behavior-cases.md](references/behavior-cases.md)：维护与评测 Dark Pulse 的 11 条验收场景。

## License

[MIT](../LICENSE) © 2026 dark

---
**Dark Pulse · 暗黑脉诊**
阶段中途三席并发把脉，打穿假闭环再继续狂奔。
[GitHub: darkmice/dark-skill-forge/dark-pulse](https://github.com/darkmice/dark-skill-forge/tree/main/dark-pulse)
—— dark
