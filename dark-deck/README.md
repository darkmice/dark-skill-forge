# Dark Deck · 暗黑简报

**Dark Deck（暗黑简报）**是 Dark Skill Forge 中的全行业高阶演示文稿与提案工程 Skill：用**识别优先的审美与意图翻译引擎**解决用户“说不出专业设计词”的根本痛点，以**统一提案规范内核（`deck.spec.json`）**锁定受众策略、事实数字账本、资产保真分诊、跨页实体-机位连续性与双记录否决记忆，再经由零外部依赖脚本编译到**全图 2K 直出 / 图底+原生文字混合 / 纯原生可编辑 16:9 OOXML** 三大渲染后端，并支持 O(1) 像素级微创修补与页码克隆同步。

## 核心能力

- **全行业受众决策引擎**：内置政府/委办局、VC/投资人、企业高管/复盘、大客户提案/招投标、发布会/峰会、技术/学术架构六大叙事弧线与证据权重矩阵。
- **0→1 与 0.5→1 双轨入口**：模糊想法智能访谈成稿；存量 `.pptx` 无损按放映顺序拆解、资产分诊与数字去重升级。
- **审美与意图翻译引擎**：从大白话感受与行业语境生成 **≥3 个世界观异构的视觉原型**供看图点选，把“太素 / 要年轻有活力 / 字体再端庄点”等直觉反馈精确映射为受控视觉参数与否决记忆。
- **7 条机器守护不变量**：单一事实源数字账本、真实资产保真（建筑/CAD/实拍严禁误重绘）、跨页实体-机位连续性图校验、唯一字体配对与零冗余英文装饰页眉、零编造溯源、O(1) 微创修补 ROI 外 0 误差、审美确认前置门禁。
- **零外部依赖 Python 工具链**：全部核心脚本仅依赖 Python 3 标准库（JPG/WebP 或系统字体可自动利用可选 Pillow / macOS `sips`）。

## 安装

```bash
ln -s "$PWD/dark-deck" ~/.agents/skills/dark-deck
```

## 目录结构

```text
dark-deck/
├── README.md
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── audience-strategy-matrix.md
│   ├── behavior-cases.md
│   ├── deck-ir-schema.md
│   ├── google-flow-playbook.md
│   ├── production-pipeline.md
│   └── taste-translation-engine.md
└── scripts/
    ├── _png_io.py
    ├── deck_ir.py
    ├── deck_pack.py
    ├── deck_patch.py
    └── deck_unpack.py
```

## 常用脚本命令

```bash
# 0.5→1 无损拆解存量 PPTX（按真实放映顺序导出文本/备注/表格/主题/图片）
python3 dark-deck/scripts/deck_unpack.py unpack legacy.pptx ./work/unpacked

# 初始化并校验唯一事实源 IR（可加 --strict-render 启用渲染前全量红线门禁）
python3 dark-deck/scripts/deck_ir.py init ./work/deck.spec.json --audience gov
python3 dark-deck/scripts/deck_ir.py validate ./work/deck.spec.json --strict-render
python3 dark-deck/scripts/deck_ir.py compile-prompts ./work/deck.spec.json --out-dir ./work/prompts

# 增删页并自动守恒页码序列
python3 dark-deck/scripts/deck_ir.py renumber ./work/deck.spec.json --remove-slide s07

# O(1) 页码批量克隆同步（ROI 外像素误差严格为 0）与总览拼图验收
python3 dark-deck/scripts/deck_patch.py sync-page-numbers ./work/slides ./work/slides_v2 --box 1760,1010,130,45 --total 24 --start-page 2 --glyph-dir ./work/glyphs
python3 dark-deck/scripts/deck_pack.py contact-sheet ./work/slides_v2 ./work/overview.png --cols 5

# 封装 16:9 标准 OOXML 并自检结构闭合性（支持 pack-images / pack-hybrid）
python3 dark-deck/scripts/deck_pack.py pack-images ./work/slides_v2 ./work/final.pptx --spec ./work/deck.spec.json
python3 dark-deck/scripts/deck_pack.py verify ./work/final.pptx --spec ./work/deck.spec.json
```

## 许可

[MIT](../LICENSE) © 2026 dark

---
**Dark Deck · 暗黑简报**
把说不出的审美，编译成让决策者拍板的零穿帮提案。
[GitHub: darkmice/dark-skill-forge/dark-deck](https://github.com/darkmice/dark-skill-forge/tree/main/dark-deck)
—— dark
