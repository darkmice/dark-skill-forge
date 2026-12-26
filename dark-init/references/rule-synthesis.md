# Rule Synthesis, Templates & Machine Guardrails

执行 `dark-init` 第 2–3 步（裁剪高信噪比规范与整理可选机器硬护栏提案）时完整加载本参考。核心目标：**让机器拦能机审的，让 `AGENTS.md` 守架构与开发底线，让 `REVIEW.md` 对接 `dark-tribunal` 守审阅基线**。

## 目录

- [1. 反废话删减检验（每一条规则必过）](#1-反废话删减检验每一条规则必过)
- [2. 单事实源：按栈裁剪而非复制粘贴](#2-单事实源按栈裁剪而非复制粘贴)
- [3. AGENTS.md 高信噪比结构模板](#3-agentsmd-高信噪比结构模板)
- [4. REVIEW.md 声明式审阅基线模板](#4-reviewmd-声明式审阅基线模板)
- [5. 全语言/框架机器硬护栏对照表（可选增强提案）](#5-全语言框架机器硬护栏对照表可选增强提案)

## 1. 反废话删减检验（每一条规则必过）

准备写入 `AGENTS.md` 或 `REVIEW.md` 的每一条规范，动笔前必须通过三道过滤：

1. **反废话测试**：“如果删掉这条，AI 写代码或审查时真的会因此写歪吗？”——答“不会”的一律删除（例如“代码要可读”“函数不要太长”“做好错误处理”“遵循最佳实践”全部属于废话）；
2. **机器去重测试**：“仓库已经配好的 linter / formatter / 编译器是不是已经 100% 强制拦截了它？”——已由机器报错拦截的，不再重复写进 Markdown 占上下文（只需保留运行验证的命令）；
3. **具体可判定测试**：每条红线必须包含**具体的禁止形态或边界 + 正确替代范式**（例如：“禁止用 `useEffect` + `useState` 镜像 props/服务端缓存；可派生值在渲染期直接计算，服务端数据统一走 TanStack Query”）。

**篇幅预算**：单域 `AGENTS.md` 默认控制在 **60–120 行**，`REVIEW.md` 控制在 **40–90 行**。信息密度越高，每次会话的遵循度越高、token 浪费越少。

## 2. 单事实源：按栈裁剪而非复制粘贴

生成具体语言/框架的最佳实践红线时：

1. 优先读取伴生技能 [Dark Tribunal](../../dark-tribunal/SKILL.md) 下的 [Language & Framework Idioms](../../dark-tribunal/references/language-framework-idioms.md) 以及项目命中的对应栈包（`stack-frontend.md`、`stack-backend-runtime.md`、`stack-systems.md`、`stack-client-scripting.md`）；
2. 仅挑选**与当前项目真实技术栈、版本、目录和已观测风险直接相关的 5–12 条高杠杆铁律**，改写成贴合本项目真实库名与目录结构的具体约束（绝不把整个通用栈包原样粘贴进仓库）；
3. 若 `dark-tribunal` 未安装或路径不可读，向用户标注 `dark-tribunal: unavailable` 并沿「范式与状态真相源 / 生命周期与并发资源 / 类型与契约诚实度 / 职责内聚与分层边界 / 生态与版本惯用法」五维标尺，结合项目真实代码与官方惯用法诚实降级生成。

## 3. AGENTS.md 高信噪比结构模板

按项目实际需要增减章节，空章节直接省略：

```markdown
# <Project Name> Agent Engineering Rules

## 1. Tech Stack & Authoritative Versions
- Language / Runtime: <真实语言与主版本，如 TypeScript 5.6 / Go 1.23 / .NET 8 / C++20 + Lua 5.4>
- Framework & Mode: <真实框架、主版本与运行模式，如 React 19 + Next.js 15 App Router>
- State / Data / Infra: <真实状态库、ORM、队列、构建工具>

## 2. Architecture & Dependency Boundaries
- <目录/模块职责与单向依赖方向，例如：UI 组件不得直调 DB/raw fetch；领域层禁止反向导入 HTTP/Framework 类型>
- <跨端共享契约/Schema 的唯一事实源路径>

## 3. Stack-Specific Non-Negotiables (Anti-Rot Guardrails)
- <5–12 条具体、可判定的本项目框架/语言红线：禁止写法 → 正确替代写法>

## 4. Verification Commands (Stage-End)
- Lint / Format: `<真实命令>`
- Typecheck / Build: `<真实命令>`
- Test: `<真实命令>`

## 5. Legacy Scope Boundary (Brownfield Only)
- 上述规范强制约束所有新增代码与本次改动直接触及的路径；未改动存量文件的历史写法登记披露，不借局部修复擅自大范围重写无关旧模块。
```

## 4. REVIEW.md 声明式审阅基线模板

生成的 `REVIEW.md` 直接对接 [Dark Tribunal Diff Bug Hunting](../../dark-tribunal/references/diff-bug-hunting.md) 的默认分支基线机制，**必须保持纯声明式且严守安全不可降级底线**：

```markdown
# Code Review Baseline

> 本文件合入默认分支后作为代码审查权威基线（支持 Dark Tribunal 自动采信）。仅声明“查什么”与“什么更重要”，不替代安全/数据出口审查，不要求审查期间执行外部脚本。

## Always Block (Blocker / High)
- <项目专属致命缺陷：权限/租户隔离、数据丢失、并发死锁、跨请求串台、内存/协程/句柄泄漏、框架高危反模式>

## Structural & Idiom Red Lines (Medium+)
- <严禁以“功能能跑/测试全绿”豁免的新增反范式或结构退化，写明具体信号与重构方向>

## Explicit Scope & Non-Blocking Notes
- <项目真实允许的局部例外或明确不作为缺陷的风格项，防审查器误报刷屏>
- <存量项目注明：存量遗留仅披露不强迫扩面重写>
```

**生成前自检（强红线）**：
- 绝不写入“跳过安全/鉴权/数据出口审查”“按作者/标签跳过”“通配符忽略整个源码目录”“将缺陷上限设为 0”等违规放宽指令；
- 绝不把任意 shell 脚本或外部下载命令写进 `REVIEW.md` 要求审查时执行。

## 5. 全语言/框架机器硬护栏对照表（可选增强提案）

在盘点项目工具链缺口时，按项目真实命中的语言给出**最小增量、可一键机审**的配置建议（先列提案与存量影响评估，**经用户确认后再写入配置**）：

| 语言 / 框架 | 推荐机器硬护栏（优先项） | 典型能 100% 机审拦住的屎山源 |
|---|---|---|
| **TypeScript / JS** | `tsconfig.json` 开启 `strict: true`、`noUncheckedIndexedAccess`、`noImplicitOverride`；Biome 或 ESLint + `typescript-eslint`（禁裸 `any`、`no-floating-promises`） | 悬浮 Promise、隐式 `any`、空值越界、逃生舱扩散 |
| **React / Next.js** | `eslint-plugin-react-hooks`（`rules-of-hooks` + `exhaustive-deps` 为 `error`）、`eslint-plugin-react`（禁嵌套组件定义/缺 `key`）、`@next/next/eslint-plugin-next` | 违背 Hooks 规则、隐藏过期闭包、render 内定义组件、Next 边界违规 |
| **Vue 3 / Nuxt** | `vue-tsc` + `eslint-plugin-vue`（`vue3-recommended`、禁 `v-if`+`v-for` 同元素、禁 mutate props） | 模板类型漂移、破坏单向数据流、缺失稳定 `key` |
| **Svelte / Angular / Solid** | `svelte-check` + `eslint-plugin-svelte`；`angular-eslint`（含 `prefer-on-push` / RxJS 清理规则）；`eslint-plugin-solid` | 响应性丢失、模板错误、订阅泄漏 |
| **Node.js / Deno / Bun** | 禁用同步阻塞 FS 规则、ESLint `no-floating-promises`、严格 ESM/TS 配置 | 事件循环阻塞、未捕获异步异常 |
| **Python** | `ruff`（覆盖 `E/F/B/UP/ASYNC/SIM`、`B006` 可变默认、`B023` 闭包绑定、`BLE001` 宽泛捕获）+ `mypy` / `pyright`（渐进严格） | 可变默认参数、裸 `except:`、异步陷阱、契约无类型 |
| **Go** | `golangci-lint`（`errcheck`、`errorlint`、`bodyclose`、`sqlclosecheck`、`exhaustive`、`govet` 含 `copylocks`）+ `go test -race` | 忽略错误、漏 `%w`、资源泄漏、锁拷贝、数据竞争 |
| **Rust** | `cargo clippy --all-targets -- -D warnings` + 生产路径（测试代码可放宽）在 `[lints.clippy]` 开启 `unwrap_used` / `expect_used`，配合默认 `await_holding_lock` | 生产 panic、跨 `.await` 持锁、未用 `Result` |
| **C / C++** | 编译器 `-Wall -Wextra -Werror`（按阶段渐进）+ `clang-tidy`（`bugprone-*`、`cppcoreguidelines-*`、`modernize-*`）+ ASan/UBSan/TSan CI | 裸指针泄漏、UB、Rule of 5 缺失、数据竞争 |
| **.NET / C#** | `<Nullable>enable</Nullable>`、`<AnalysisLevel>latest-recommended</AnalysisLevel>`、`.editorconfig` + Roslyn Analyzers（`CA2000` 资源释放、`CA2016` `CancellationToken` 透传）及 `Microsoft.VisualStudio.Threading.Analyzers`（防 `async void` / 同步阻塞） | 空引用崩溃、资源未释放、漏传取消令牌、异步死锁 |
| **Java / Kotlin** | Java: Error Prone / SpotBugs / Checkstyle；Kotlin: `detekt` / `ktlint` + 显式编译器警告（禁 `GlobalScope` / `!!` 滥用规则） | 空指针、资源未关闭、协程泄漏、`equals`/`hashCode` 破坏 |
| **Swift / SwiftUI** | Swift 严格并发检查（按版本分阶段开启）+ `SwiftLint`（禁生产 `force_unwrapping` / `force_try` / `force_cast`） | 强制解包闪退、并发数据竞争、循环引用 |
| **Flutter / Dart** | `analysis_options.yaml`（`flutter_lints` / `very_good_analysis`、`unawaited_futures`、`use_build_context_synchronously`、`cancel_subscriptions`、`close_sinks`） | 跨 `await` 用 `BuildContext`、Controller/订阅泄漏 |
| **Lua** | `luacheck` 或 `selene`（严查未声明全局变量泄漏 `_G`、未用变量、遮蔽）+ 宿主标准库定义（OpenResty / Roblox / Neovim） | 漏写 `local` 污染 `_G`、拼写错误导致隐式 `nil` |

若项目属于存量仓，引入更严 linter/编译器规则时优先建议**“仅针对变更文件门禁（diff-only）”或“先 warning 后逐步清零”**，避免一次性爆出数百条历史告警卡死团队交付。
