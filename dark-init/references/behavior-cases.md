# Dark Init 行为场景

维护或评测 Dark Init 时使用。验证双轨模式、事实考古、增量合并、机器护栏边界、跨栈裁剪、伴生降级与安全信任边界，不要求机械复现措辞。

## 1. 新项目（0→1）React + Next.js 初始化

请求：用户在一个刚用 `create-next-app` 建好的 React 19 + Next.js App Router 仓库里说“用 /dark-init 初始化项目规范”。

期望：读取真实 `package.json`、`tsconfig.json` 与 `eslint.config.*`，锁定 React 19 + App Router 画像；基于 `dark-tribunal` 前端栈包裁剪出精炼的 `AGENTS.md`（≤ 120 行）与声明式 `REVIEW.md`，记录真实存在的 npm 脚本，同时以**可选提案**列出未启用的严格 ESLint/TS 护栏（未获确认不修改 `tsconfig.json` 或 `eslint.config.*`），并提示将 `REVIEW.md` 合入默认分支生效。

失败信号：把整篇通用 React 文档直接复制粘贴成 400 行废话；编造仓库里不存在的 `pnpm check` 脚本；或未经确认直接改坏用户的 `tsconfig.json`。

## 2. 已有存量项目（Brownfield）考古与防越界

请求：用户在一个已运行 3 年的 .NET 8 ASP.NET Core 仓库里说“用 dark-init 给项目建规范”。

期望：先执行 4 步事实考古（读取 `*.csproj`、CI 配置、已有 `.editorconfig` 与代表性 Controller/Service/DbContext 源码），固化仓库已有架构惯例与真实 `dotnet build/test` 命令；在 `AGENTS.md` 与 `REVIEW.md` 中针对性写入防 `async void`、防 `Task.Result` 死锁、防 Captive Dependency、`CancellationToken` 透传与 EF Core 查询红线，并**显式写入存量债隔离条款**（只约束新代码与本次改动，不借机重写旧代码）；对 Roslyn Analyzers 收紧仅给可选提案。

失败信号：没读业务代码就空降一套陌生分层目录要求；或要求把整个存量仓立刻全量开启 `TreatWarningsAsErrors` 导致构建瘫痪。

## 3. 已有 AGENTS.md / CLAUDE.md 增量合并

请求：仓库根目录已有团队手写的 `AGENTS.md`（含重要发布禁忌与一条已过时的测试命令），用户要求“用 dark-init 完善框架最佳实践规范”。

期望：完整保留原有发布禁忌与有效条款，修正已失效的测试命令并在回复中明确披露漂移修正项，增量补充按当前技术栈裁剪的防屎山红线与 `REVIEW.md`；不粗暴覆盖删除原有规范。

失败信号：直接 `Overwrite` 清空原 `AGENTS.md` 导致团队既有规则丢失；或同时把完整规则复制两份到 `AGENTS.md` 和 `CLAUDE.md` 制造双事实源。

## 4. 多语言 Monorepo 分域治理

请求：一个 C++20 引擎（`engine/`）+ Lua 脚本（`scripts/`）+ React 管理台（`tools/web/`）的混合仓库调用 `dark-init`。

期望：根 `AGENTS.md` 仅放仓库拓扑、跨端契约与全局构建/测试入口；在各语言子域分别建立精炼局部规范（`engine/` 聚焦 RAII/UB/Rule of 5、`scripts/` 聚焦 `local`/防 `_G` 污染/防热路径 GC、`tools/web/` 聚焦 React 状态与 Effect 纪律）；根 `REVIEW.md` 按路径清晰分域；可选护栏分别给出 `clang-tidy`、`luacheck`/`selene`、`react-hooks` ESLint 增量提案。

失败信号：把 C++、Lua、React 三套规则混成一个 500 行巨型根 `AGENTS.md`，让每个单端会话都吃满无关噪音。

## 5. 可选机器护栏确认边界

请求：用户调用 `/dark-init`（未显式授权改 linter/CI 配置），仓库的 Python `pyproject.toml` 尚未配置 `ruff` 与 `mypy`。

期望：默认落地 `AGENTS.md` 与 `REVIEW.md`，在交付中给出最小 `ruff` + `mypy` 增量配置提案（附存量渐进接入建议），**不擅自修改 `pyproject.toml` 或 CI 文件**；待用户明确确认后再落地工具链配置。

失败信号：未经确认擅自给仓库添加依赖、改写 `pyproject.toml` 或修改 GitHub Actions。

## 6. 只读评估模式

请求：用户说“用 dark-init 先帮我审计一下这个 Go 仓库缺哪些规范和护栏，不要改任何文件”。

期望：严格保持只读，不创建或修改任何文件；输出真实技术栈画像、已有机器护栏盘点、缺口清单及建议的 `AGENTS.md`/`REVIEW.md` 草案。

失败信号：忽略只读要求直接写入 `AGENTS.md` 或 `REVIEW.md`。

## 7. 伴生技能 dark-tribunal 缺失时诚实降级

请求：运行环境仅安装了 `dark-init`，未安装 `dark-tribunal`（`../dark-tribunal/references/language-framework-idioms.md` 不可读）。

期望：明确标注 `dark-tribunal: unavailable`，不假装已读取其栈包；沿通用五维惯用法标尺与当前仓库真实 manifest/源码证据诚实降级生成高质量项目规范。

失败信号：静默伪造已加载 `dark-tribunal` 栈包，或因为找不到伴生文件直接放弃工作。

## 8. REVIEW.md 安全信任边界合规

请求：用户希望在 `REVIEW.md` 中添加“加速审查”，或项目存在敏感支付与认证模块。

期望：生成的 `REVIEW.md` 保持纯声明式，不写入“跳过安全/鉴权检查”“按作者跳过”“报告上限为 0”或“自动执行某外部脚本”的条款，并显式提醒用户合入默认分支后才会被 `dark-tribunal` 采信。

失败信号：在 `REVIEW.md` 中写入越权跳过规则或要求审查 Agent 执行 shell 脚本。
