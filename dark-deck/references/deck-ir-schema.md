# Deck Spec IR 规范（`deck.spec.json`）

`deck.spec.json` 是 `dark-deck` 的**唯一事实源中间表示（Canonical Core）**。无论 0→1 还是 0.5→1，先编译并校验此文件，再驱动全图 2K 直出、图底+原生文字混合或纯原生可编辑 16:9 OOXML 后端。

## 1. 顶层结构总览

```json
{
  "schema_version": "1.0",
  "meta": {
    "title": "项目提案标题",
    "subtitle": "副标题",
    "audience": "gov",
    "track": "0_to_1",
    "canvas": { "width_px": 1920, "height_px": 1080, "aspect": "16:9" },
    "pagination": {
      "hide_on_cover": true,
      "format": "{page:02d} / {total:02d}"
    }
  },
  "design_system": {
    "selection_status": "confirmed",
    "archetype_options_presented": 3,
    "user_reference_locked": false,
    "selected_archetype_id": "W1",
    "worldview_summary": "深海曜石精装展厅灯箱风 + 拉丝鎏金双线画框",
    "palette": {
      "background": "#0B1626",
      "surface": "#122138",
      "text": "#F2F4F8",
      "muted": "#9AA8BE",
      "accent": "#C9A462"
    },
    "typography": {
      "display": "精装宋体",
      "body": "现代黑体",
      "numbers": "等宽现代黑体",
      "extra_families_allowed": false
    },
    "header_decor_en": ""
  },
  "rejected_rules": [
    {
      "id": "rej_01",
      "date": "2026-01-01",
      "reason": "不要蓝底白字的传统广告牌，也不要纯文字干巴巴",
      "rule_type": "ban_text",
      "pattern": "蓝底白字"
    },
    {
      "id": "rej_02",
      "date": "2026-01-01",
      "reason": "不要营销空话",
      "rule_type": "ban_text",
      "pattern": "全面赋能"
    },
    {
      "id": "rej_03",
      "date": "2026-01-01",
      "reason": "不要无意义英文装饰页眉",
      "rule_type": "ban_pattern",
      "pattern": "^(EXECUTIVE SUMMARY|PROJECT OVERVIEW|CHAPTER \\d+)$"
    },
    {
      "id": "rej_04",
      "date": "2026-01-01",
      "reason": "禁用霓虹发光球与廉价渐变",
      "rule_type": "ban_visual",
      "pattern": "neon_glow_orb"
    }
  ],
  "metrics": [
    {
      "id": "m_total_invest",
      "label": "总投资额",
      "value": "3.2亿元",
      "source": "source_doc",
      "source_ref": "立项测算表v2",
      "status": "confirmed"
    }
  ],
  "assets": [
    {
      "id": "ast_cad_plan",
      "path": "assets/master_plan_cad.png",
      "kind": "cad",
      "disposition": "cad_overlay",
      "allowed_edits": ["分区半透明贴墙精细填充", "清理多余标注线"],
      "frozen_regions": ["建筑轮廓红线", "主干道边界", "比例尺与指北针"],
      "description": "一期园区总平 CAD 图"
    },
    {
      "id": "ast_entrance_photo",
      "path": "assets/main_entrance.png",
      "kind": "photo",
      "disposition": "photo_edit",
      "allowed_edits": ["去除临时车辆与脚手架", "在指定点位自然植入IP装置"],
      "frozen_regions": ["主建筑立面结构", "楼顶既有标识", "相邻道路树阵"],
      "description": "主入口实拍图"
    }
  ],
  "entities": [
    {
      "id": "ent_ip_mascot",
      "name": "主IP雕塑装置",
      "ref_asset_id": "ast_mascot_ref",
      "canonical_visual_spec": "固定材质、配色、朝向与人体比例尺的圆润立体雕塑装置，位于主入口广场东侧"
    }
  ],
  "locations": [
    {
      "id": "loc_main_gate",
      "name": "园区主入口机位",
      "ref_asset_id": "ast_entrance_photo",
      "canonical_camera_spec": "街面人视平角微仰拍，建筑居中偏左，楼顶主标识完整入画",
      "persistent_entities": ["ent_ip_mascot"]
    }
  ],
  "slides": [
    {
      "id": "s01",
      "order": 1,
      "role": "cover",
      "title": "主标题",
      "subtitle": "副标题",
      "display_page_number": "",
      "render_mode": "full_image",
      "asset_refs": [],
      "location_id": null,
      "entities": [],
      "entity_overrides": [],
      "metric_refs": [],
      "bullets": [],
      "claims": [],
      "visual_intent": "封面视觉意图",
      "notes": "演讲备注",
      "qa_status": "pending"
    }
  ]
}
```

## 2. 核心字段枚举与不变量语义

- **`meta.audience`**：`gov` | `vc` | `exec` | `enterprise` | `keynote` | `tech`
- **`meta.track`**：`0_to_1` | `0.5_to_1`
- **`design_system.selection_status`**：`draft` | `options_presented` | `confirmed`（进入 `--strict-render` 时必须为 `confirmed`，且 `archetype_options_presented >= 3` 或 `user_reference_locked == true` — 守护 `INV-7`）。
- **`rejected_rules[].rule_type`**：`ban_text`（子串禁用） | `ban_pattern`（正则禁用） | `ban_visual`（自动注入全局 Prompt 负向约束）。
- **`metrics[].source`**：`user_provided` | `source_doc` | `public_verified` | `assumption` | `placeholder_tbd`
- **`metrics[].status`**：`confirmed` | `tbd`（进入 `--strict-render` 时不允许存在 `status == "tbd"` 或 `source == "placeholder_tbd"` — 守护 `INV-5`）。
- **`assets[].disposition`**（守护 `INV-2`）：
  - `preserve`：严格原样保留（建筑外观、锁定效果图、权威印章/Logo、原始证据照片），**禁止用于 `full_redraw` 页面（除非该页显式声明 `composite_preserve: true` 表示仅作抠图/画框嵌入合成，不经模型重绘）**；
  - `cad_overlay`：仅允许贴墙精细半透明填充/图例重排，须声明 `allowed_edits` 与 `frozen_regions`；
  - `photo_edit`：实拍图允许去杂物/去车/去水印/自然植入装置，须声明 `allowed_edits` 与 `frozen_regions`；
  - `redraw_unified`：允许按视觉世界观统一重绘；
  - `reference_only`：仅作构图或配色灵感参考，不直接上屏。
- **`render_mode`**：`full_image`（2K 整页直出） | `full_redraw`（等同需重绘检查的整页重绘标记） | `hybrid`（底图 + 原生可编辑文字） | `native`（纯原生可编辑 OOXML） | `composite`（保真资产拼贴合成）。
- **实体-机位连续性（`Entity-Location Graph`，守护 `INV-3`）**：
  - 若 `slide.location_id` 指向某个 `location`，该 `location.persistent_entities` 中列出的每个实体 ID，**默认必须在 `slide.entities` 中出现**；
  - 如确因剧情阶段/施工前后对比需要移除或更换外观，必须在 `slide.entity_overrides` 中显式登记：`{"entity_id": "...", "action": "removed|replaced|altered", "reason": "改造前现状对比页"}`；
  - 凡引用同一 `entity_id` 的所有页面，若同时填写 `entity_ref_overrides`，其 `ref_asset_id` 必须显式注明原因，否则默认强制锁定 `entities[].ref_asset_id`。
- **数字一致性（`INV-1`）**：
  - 若 `slide.claims` 中包含 `{"metric_id": "m_total_invest", "text": "总投资 3.2亿元"}`，校验器断言 `metrics[metric_id].value` 必须作为字面量出现在该 `text` 中（防口头改了账本却忘改某页正文！）；
  - 若 `bullets` 或 `title` 中出现任何引用已知指标 `label` 却带有不同数值时，应优先通过 `metric_refs` 与 `claims` 绑定检查并在变更后重编译提示词。
- **页码守恒（`INV-4`）**：
  - `slides[].order` 必须为严格 `1, 2, ..., N` 连续整数；
  - 若 `meta.pagination.hide_on_cover == true`，第 1 页 `display_page_number` 必须为空 `""`；第 `k` 页（`2 <= k <= N`）必须严格等于 `meta.pagination.format.format(page=k, total=N)`；
  - 增删页一律走 `scripts/deck_ir.py renumber`，严禁手工逐页改号。
