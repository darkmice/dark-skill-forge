# Language & Framework Idioms / 最佳实践与防屎山审查

任何可执行代码变更、代码审查、重构或 Bug 修复（Standard / Strict；若 Lite 首轮发现涉及可执行代码则随升级一并加载）均须加载本参考。代码实现阶段亦须前置遵循本参考与对应栈包的核心范式，先防写出屎山，再经两轮对抗反证。目标不是做机械风格挑刺，而是根据项目真实技术栈与版本，识别“功能能跑、单测能过，但违背语言/框架核心范式、正在制造结构性屎山”的实质反模式。

## 目录

- [1. 先建技术栈与版本画像](#1-先建技术栈与版本画像)
- [2. 通用防屎山五维惯用法标尺](#2-通用防屎山五维惯用法标尺)
- [3. 按需加载语言与框架栈包](#3-按需加载语言与框架栈包)
- [4. 实质反模式 vs 纯风格偏好与定级标尺](#4-实质反模式-vs-纯风格偏好与定级标尺)
- [5. 嵌入双轮对抗与防补丁退化协议](#5-嵌入双轮对抗与防补丁退化协议)
- [6. 关闭条件](#6-关闭条件)

## 1. 先建技术栈与版本画像

动手审查代码前，先与 [Project Attributes](project-attributes.md) 同步识别真实技术栈，严禁靠猜测套用过时规则或跨栈乱审：

- **读取事实源**：检查 `package.json`、`tsconfig.json`、`eslint`/`biome` 配置、`next.config.*`/`vite.config.*`/`nuxt.config.*`/`svelte.config.*`/`angular.json`、`go.mod`、`pyproject.toml`/`requirements*`、`Cargo.toml`、`*.csproj`/`global.json`、`CMakeLists.txt`/`Makefile`、`pom.xml`/`build.gradle*`、`pubspec.yaml`、`Package.swift`/`*.xcodeproj`、`.luacheckrc`/`selene.toml`/`nginx.conf` 等 manifest 与受影响文件扩展名；
- **锁定四项关键画像**（记录在内部审查基线中；按主 Skill 公理 5，仅在存在版本/模式 `unknown`、阻塞或用户要求详表时对外展开）：
  1. **语言与主版本**：如 TypeScript 5.x（`strict` / `strictNullChecks`）、Go 1.22+（循环变量语义已变）、Python 3.12+、Rust edition 2021/2024、C++17/20、.NET 8/9、Swift 6 并发模式、Lua 5.1/LuaJIT vs 5.4；
  2. **核心框架、主版本与运行模式**：如 React 18 vs 19、React Compiler、Next.js App Router vs Pages Router、Vue 3 Composition API、Svelte 5 Runes vs Svelte 4、Angular Standalone/Signals、ASP.NET Core、OpenResty/游戏引擎等；
  3. **状态/数据/并发基础设施**：如 TanStack Query / SWR / Zustand / Pinia / NgRx、ORM（Prisma / Drizzle / SQLAlchemy / EF Core / GORM / JPA）、协程或消息框架；
  4. **仓库既有静态规则与惯例**：`AGENTS.md`、`REVIEW.md`、linter/analyzer 配置与目录约定（遵守 [Diff Bug Hunting](diff-bug-hunting.md) 的默认分支规则信任边界）。

未确认版本或模式时标为 `unknown`，避免基于错误版本假设产生误报。跨分支 PR 或代码片段审查时遵守 [Diff Bug Hunting](diff-bug-hunting.md) 的跨分支保护：优先核对目标分支/PR 基线的 manifest，若本地文件与目标 diff 基线不一致或缺少 manifest，仅依据目标 diff 中的语法/导入信号推断并将未证实的版本/模式标为 `unknown`，严禁拿本地错分支的 manifest 误判版本。

## 2. 通用防屎山五维惯用法标尺

无论项目使用哪种语言或框架（包括栈包未单独列出的 Elixir、Ruby/Rails、PHP/Laravel、Zig、Scala、OCaml 等），都按以下五维以该栈官方惯用法展开审查：

1. **范式与状态单一真相源**：是否违背该语言/框架的核心数据流与所有权模型（如把可派生值抄成冗余状态再靠副作用手动同步、多处维护镜像状态导致漂移、直接修改不可变数据或绕过框架抽象直操底层状态）？
2. **生命周期、资源与并发模型**：是否正确遵守组件/协程/线程/任务/句柄/锁的创建、清理、取消、背压与幂等边界（泄漏、异步竞态、缺失 cleanup/RAII/dispose、事件循环阻塞、错误共享可变状态）？
3. **类型与契约诚实度**：是否滥用语言逃生舱（`any`、强转、`@ts-ignore`、`unsafe`、强制解包 `!`/`!!`、裸字典/魔法字符串、忽略错误码）掏空静态检查或构造出“不可能状态”？
4. **职责内聚与结构防退化**：是否在制造上帝组件/上帝函数（把数据获取、状态机、业务规则、协议转换、展示层揉成一团）、深层透传、复制粘贴分叉逻辑、或只能靠人脑记忆隐式执行顺序才能理解的副作用链？
5. **生态与版本惯用法**：是否重造项目已有数据/状态原语、混用跨代过时 API、违背当前主版本语义或踩中框架已知的退化/重渲染/GC 抖动路径？

## 3. 按需加载语言与框架栈包

根据第 1 节锁定的画像，**只加载与本次受影响代码实际匹配的栈包**（多栈混合仓如 Rust+React 或 C+++Lua 按实际触及面加载多个），绝不对无关栈浪费上下文或跨栈乱套规则：

| 命中技术栈 | 强制加载栈包 |
|---|---|
| React / Next.js / React Native、Vue 3 / Nuxt、Svelte / SvelteKit、Angular、Solid、前端 TypeScript / JavaScript | [stack-frontend.md](stack-frontend.md) |
| Node.js / Deno / Bun 后端（含 TS/JS 后端）、Python（FastAPI / Django / asyncio）、.NET / C#、Java / Kotlin、SQL / ORM | [stack-backend-runtime.md](stack-backend-runtime.md) |
| Go、Rust、C / C++ | [stack-systems.md](stack-systems.md) |
| Swift / SwiftUI、Flutter / Dart、Lua（OpenResty / 游戏引擎 / 嵌入脚本） | [stack-client-scripting.md](stack-client-scripting.md) |
| 其他未单列语言或框架 | 沿第 2 节五维标尺 + 仓库已有规范与该栈当前版本官方惯用法动态展开，不得跳过 |

若项目默认分支已合入由 `dark-init` 或团队维护的 `AGENTS.md` / `REVIEW.md`，以其锁定的项目级红线与架构边界为第一优先，同时用对应栈包兜底防漏查。

## 4. 实质反模式 vs 纯风格偏好与定级标尺

必须严格区分“违背框架/语言本质约束的实质缺陷”与“个人审美偏好”，既不放过屎山，也不当机械刷屏的格式化警察：

- **判定为实质缺陷（必须登记，按归因进入默认修复队列）**：
  - **Blocker / High**：明确会导致运行时故障、内存安全/UB、数据错乱、状态失真、用户数据串台、内存/协程/句柄/订阅泄漏、死锁/死循环渲染、焦点/输入丢失或安全边界击穿的反模式；
  - **Medium**：当前未必立刻报错，但直接破坏框架核心范式、制造双真相源或结构性耦合、后续维护必然演变为屎山的设计退化（如 `useEffect`+`useState` 镜像派生状态、服务端缓存重复抄到本地 state、动态列表用 `index` 作 `key`、上帝组件/上帝函数、`any`/双断言掏空关键契约、互斥状态堆叠布尔开关而非可辨识联合、ORM N+1 热点查询、Lua 漏写 `local` 污染 `_G` 等）；
  - **Low**：局部偏离语言/框架惯用法、增加认知负担但影响面局限，在当前 diff 范围内可低成本顺手改净。
- **不登记为缺陷（纯风格偏好）**：
  - 无实质差异的写法偏好（如箭头函数 vs 函数声明、个人目录命名口味）；
  - 无测量依据或无稳定引用契约时的机械微优化（如要求给便宜计算硬加 `useMemo`/`useCallback`）；
  - 与仓库既有配置/规范相冲突的外部教条。
- **归因与范围纪律**：
  - **`新增引入`** 与 **`本次重暴露`**（例如在已有组件上继续叠 `useEffect` 补丁、在坏架构上继续堆耦合字段）均属当前任务默认必修项，**严禁以“功能能跑/测试已绿”为由豁免**；
  - **`存量遗留`**（未改动旧文件中的历史坏写法）默认记录披露而不擅自扩面重写整个旧模块，除非直接阻塞本次交付正确性或安全。

## 5. 嵌入双轮对抗与防补丁退化协议

将本参考与命中栈包嵌入 Dark Tribunal 的两轮审查，而不是附在末尾流于形式：

- **第一轮（覆盖审查）**：按第 1 节锁定的技术栈画像与命中的栈包，逐项核查受影响代码是否违背对应语言/框架最佳实践与通用五维标尺；把确认的实质反模式按主 Skill 统一发现格式登记（写明违反的框架/语言不变量、具体退化或触发路径，以及符合该栈惯用法的最小重构方案）；可写任务集中重构修复而非打表面补丁，只读任务按主 Skill 授权边界仅标 `reported` 并输出重构建议、不修改工作区。
- **第二轮（资深 Maintainer 视角差异化反证）**：切换审查视角，脱离“它现在能不能运行”的局部思维，强制追问三件事：
  1. **范式反演**：按该语言/框架官方最佳实践重新建模这段新增逻辑，能否消掉一整类状态同步、副作用、锁或边界分支？
  2. **症状 vs 根因**：新增的 `useEffect`、`watch`、状态标志位、类型强转、重试、`sleep`/`setTimeout` 或兜底判断，是在解决真实业务需求，还是在掩盖上游状态归属/所有权/抽象边界错误？
  3. **防“修复引入反模式补丁”（Anti-Patch-Rot Audit，可写任务适用）**：重点复审第一轮修复 diff——严厉拦截为了快速消错而打上的反惯用法补丁（例如加 `eslint-disable`、`@ts-ignore`、`as any`、`setTimeout(..., 0)` 掩盖时序竞态、补一个 `useEffect`/`watch` 强制同步状态、空 `catch` 吞异常、无脑 `.clone()` 或裸加全局锁）。发现此类补丁一律驳回并重构根因，随后触发关闭轮；只读任务无修复 diff 时，将本项聚焦于排查目标 diff 中已存在的反惯用法补丁与隐藏状态耦合。

## 6. 关闭条件

涉及可执行代码的任务关闭前须满足：

- 技术栈与版本画像已基于真实 manifest/配置识别（版本/模式无法确认时显式标 `unknown`），且仅加载并启用了匹配栈的规则、未跨版本误报；
- 通用五维标尺与命中的语言/框架栈包已在两轮中完成审查与对账；
- 第二轮已执行资深 Maintainer 范式反演与防补丁退化复审，确认首轮修复未引入新的反惯用法补丁；
- 范围内 `新增引入` 与 `本次重暴露` 的实质反模式已修复或记录明确风险接受，且未用“单测通过/功能能跑”替代最佳实践与结构健康审查；
- 纯风格偏好未被混充缺陷，未改动存量代码未被擅自越界重写。
