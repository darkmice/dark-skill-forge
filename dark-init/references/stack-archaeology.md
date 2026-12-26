# Stack Archaeology & Dual-Track Discovery

执行 `dark-init` 第 1 步（判模式与事实考古）时完整加载本参考。目标是用真实仓库证据锁定技术栈、架构惯例与历史债边界，杜绝凭印象空降外来教条。

## 目录

- [1. 模式判定：Greenfield vs Brownfield](#1-模式判定greenfield-vs-brownfield)
- [2. Mode A：新项目（0→1）最小对齐协议](#2-mode-a新项目01最小对齐协议)
- [3. Mode B：已有项目四步事实考古](#3-mode-b已有项目四步事实考古)
- [4. 多语言 Monorepo 分域规范策略](#4-多语言-monorepo-分域规范策略)
- [5. 已有规范文件增量合并协议](#5-已有规范文件增量合并协议)
- [6. 存量债隔离原则](#6-存量债隔离原则)

## 1. 模式判定：Greenfield vs Brownfield

先检查仓库根目录与提交/源码状况：

- **Mode A（Greenfield）**：仓库为空、仅含初始化模板/脚手架、或尚未产出实质业务代码；
- **Mode B（Brownfield）**：仓库已存在业务源码、依赖锁文件、CI 流水线或既有规范文档。

若仓库属于“已有脚手架但尚无业务代码”的中间态，按 Mode A 对齐目标规范，但必须读取脚手架中已生成的真实 manifest、版本和脚本命令。

## 2. Mode A：新项目（0→1）最小对齐协议

新项目若用户已明确给出技术栈与形态，直接进入第 2 步合成规范；仅在影响核心架构红线的关键信息缺失时，一次性提出 **1–3 个高杠杆问题**：

1. **核心技术栈与主版本/运行模式**（如 React 19 + Next.js App Router 还是 Vite SPA；Go/Rust/Python/.NET/C++/Lua 具体运行宿主）；
2. **状态与数据层约定**（如服务端状态用 TanStack Query 还是框架 Loader；ORM / 数据库迁移工具）；
3. **验证门槛预期**（如是否要求严格模式、是否需要顺带生成机器 linter 配置提案）。

不问无影响细节（如缩进 2 空格还是 4 空格、单引号还是双引号）。

## 3. Mode B：已有项目四步事实考古

已有项目严禁跳过源码直接套模板，必须按序采集四层真实证据：

1. **清单与版本层（Manifests）**：
   - 读取对应语言/框架的真实清单与构建配置：`package.json`、`tsconfig.json`、`next.config.*` / `vite.config.*` / `nuxt.config.*` / `svelte.config.*` / `angular.json`、`go.mod`、`pyproject.toml` / `requirements*`、`Cargo.toml`、`*.csproj` / `Directory.Build.props` / `global.json`、`CMakeLists.txt` / `Makefile`、`pom.xml` / `build.gradle*`、`Package.swift` / `*.xcodeproj`、`pubspec.yaml`、`.luacheckrc` / `selene.toml` / `nginx.conf` 等；
   - 提取真实主版本、已安装的核心库与真实可执行的验证命令（`scripts`、`Makefile` target、CI workflow 中的 lint/typecheck/test/build 命令）。
2. **工具链与门禁层（Existing Guardrails）**：
   - 读取已有 `.eslintrc*` / `eslint.config.*` / `biome.json`、`.golangci.yml`、`ruff.toml` / `pyproject.toml [tool.ruff]`、`clippy.toml`、`.editorconfig`、`.clang-tidy`、`.swiftlint.yml`、`detekt.yml`、`.github/workflows/*` 等；
   - 记录哪些规则已经被机器强制执行（后续不再重复写入 `AGENTS.md`），哪些致命漏洞尚无机器覆盖（记入可选工具链增强提案）。
3. **已有规范与记忆层（Existing Docs）**：
   - 检查根目录与子目录是否已存在 `AGENTS.md`、`CLAUDE.md`、`REVIEW.md`、`DESIGN.md`、`CONTRIBUTING.md`、`.cursorrules` / `.cursor/rules/*`；
   - 识别这些文档中哪些规则仍有效、哪些已与当前代码漂移过时。
4. **真实代码样本层（Code Sampling）**：
   - 抽样阅读每个核心域的 **3–5 个代表性业务文件**（入口路由、核心状态/服务、数据访问层、典型组件/模块与测试文件）；
   - 提炼本项目实际采用的目录分层、错误处理模式、依赖注入/状态管理惯例，以及肉眼可见的高频反模式热点（例如随处可见的 `useEffect` 同步状态、跨层直调 DB、`any` 泛滥、Lua 漏写 `local`、C++ 裸指针等）。

## 4. 多语言 Monorepo 分域规范策略

当仓库同时包含多种语言或独立子应用（如 `apps/web` React + `services/api` Go + `crates/core` Rust，或 `engine/` C++ + `scripts/` Lua）时：

- **根目录 `AGENTS.md`**：只承载全仓通用事实（仓库拓扑图、跨端共享契约与唯一事实源、全局验证入口、跨语言通用纪律），绝不堆砌单一子语言的框架细节；
- **子目录局部 `AGENTS.md`**：在各自语言/子应用根目录（如 `apps/web/AGENTS.md`、`services/api/AGENTS.md`）沉淀该栈专属的版本画像、分层边界、核心防屎山红线与局部验证命令；
- **根目录 `REVIEW.md`**：按路径段落清晰分域（如 `## Frontend (apps/web/)`、`## Backend (services/api/)`），便于 `dark-tribunal` 按 diff 路径精准命中规则而不互相污染。

## 5. 已有规范文件增量合并协议

仓库已存在 `AGENTS.md`、`CLAUDE.md` 或 `REVIEW.md` 时，遵循以下合并纪律：

- **保留既有权威**：用户或团队已明确写下的业务规则、发布限制、合规条款与自定义工作流必须原样保留；
- **识别并披露漂移**：若既有文档中的命令、目录或版本已失效（例如写着旧版脚本名或已废弃框架），标注并修正，同时在交付说明中点出改动原因；
- **单源引用防双写**：若仓库同时服务多个 Agent 客户端（如已有 `CLAUDE.md` 且需补 `AGENTS.md`），避免把同一套 100 行规范复制粘贴两份；约定一份为主规范，另一份仅保留必要客户端差异或短指针；
- **显式标注新增段**：合并完成后向用户清晰列出“保留了什么、修正了什么漂移、新增了什么防屎山红线”。

## 6. 存量债隔离原则

在存量项目中立规最容易犯的错，是刚定完新规范就导致后续每个小修小补都被迫重写整个旧模块。在 Brownfield 产出的 `AGENTS.md` 与 `REVIEW.md` 中，**必须显式写入存量债隔离条款**：

- 所有新写入的框架最佳实践与防屎山红线，**强制约束 `新增代码` 与 `本次改动直接触及或恶化的路径`**；
- 对未改动文件中的历史坏写法（存量遗留），审阅时登记披露但**不借局部修复之名擅自大范围重写无关旧文件**，除非直接阻塞本次交付正确性或安全；
- 确需系统清理的存量债，另起独立专项重构任务推进（可衔接 `dark-prune` 或 `dark-ccpm`）。
