# Stack Pack · Frontend Frameworks & TypeScript

由 [Language & Framework Idioms](language-framework-idioms.md) 按技术栈画像按需加载。仅启用与受影响前端代码实际匹配的区块，不跨框架、不跨版本误报。

## 1. React / Next.js（含 React Native）

React 屎山最常表现为“功能能跑、单测全绿，但用 `useEffect` 和冗余状态把声明式模型写成了命令式补丁网”：

- **派生状态与单一真相源（You Might Not Need an Effect）**：
  - 禁止用 `useEffect` + `useState` 同步可由 props/state 直接计算的值（应渲染期直接派生，昂贵计算再酌情 memo）；
  - 禁止把 props 镜像进 `useState` 再靠 `useEffect` 反向重置（优先完全受控、非受控用 `key` 重置子树、或提炼明确草稿态）；
  - 禁止把服务端缓存（TanStack Query / SWR / Router Loader / RSC 数据）重复抄进本地 `useState` 造成双真相源漂移；
  - 禁止用 `useEffect` 驱动本应放在事件处理函数中的用户动作（如设 `shouldSubmit` state 再在 effect 中发请求）；
  - 基于前一状态更新（尤其在异步、回调或批量更新中）须使用函数式更新 `setState(prev => ...)`，高开销初始值计算须使用惰性初始化 `useState(() => ...)`。
- **Effect 纪律、竞态与 StrictMode 幂等**：
  - `useEffect` 仅用于与外部系统同步（订阅、定时器、DOM、非受控第三方实例）；注册资源必须返回完整 cleanup 且耐受 StrictMode 双挂载/卸载；
  - Effect 内手动异步请求必须防竞态（`AbortController` 或 `ignore` 标志，优先复用项目已有请求库）；
  - 严禁用 `// eslint-disable-next-line react-hooks/exhaustive-deps` 掩盖过期闭包；排查把每次渲染新建的对象/数组/内联函数直接塞进依赖数组导致死循环或反复重订阅。
- **渲染纯净度、Hooks 规则与 Reconciliation**：
  - 严禁在组件 render 函数内定义另一个组件（父渲染每次重建类型、卸载重挂载子树并丢失焦点/状态）；
  - 严禁在渲染期直接 mutate `state`、`props` 或读写渲染依赖的 `ref.current`；严禁条件/循环/早返回后调用 Hook；
  - 可增删/排序/过滤列表严禁用数组 `index` 作 `key`，任何列表严禁用 `Math.random()`/`Date.now()` 作 `key`；条件渲染防 `{count && <Comp />}` 渲染裸 `0`。
- **组件边界、Context 与引用稳定性**：
  - 识别“上帝组件”（单组件混杂多路请求、复杂状态机、多弹窗与数百行 JSX，或高频局部输入态抬得过高引发整页重绘）——下沉状态、拆自定义 Hook / 纯展示子组件、用组合（`children`/slots）替代机械多层 prop drilling；
  - Context Provider 传内联新对象 `value={{ a, b }}` 或混放高频变动值与稳定 dispatch/配置引发全树重绘；
  - 拒绝无证据微优化噪声：不机械要求到处包 `useMemo`/`useCallback`（启用 React Compiler 时更勿画蛇添足），仅在引用作 Effect 依赖、传给 `React.memo` 重子树或实测昂贵计算时要求稳定。
- **元框架与版本边界（Next.js App Router / React 19）**：
  - App Router 最小化 `"use client"` 边界，防止整页丧失 SSR、拉大客户端 bundle 或误把服务端密钥/仅服务端模块引入 Client；
  - 核查 Server → Client props 可序列化性，避免 Client 用 `useEffect` 制造可由 Server 并行拉取的瀑布流；核查缓存失效（`revalidatePath`/`revalidateTag`）、`Suspense` 与错误边界；按 React 18 vs 19 实际版本核对 `ref` 透传与 Actions API。

## 2. TypeScript / JavaScript

- **类型防线不被掏空**：拦截新增 `any`、双重强转 `as unknown as T`、无前置守卫的 `!` 非空断言、`@ts-ignore`（确需压制须用 `@ts-expect-error` 并写明原因）；
- **让非法状态不可表示**：互斥状态（如 `loading / success / error` 或多态业务对象）堆叠独立可选字段/布尔开关导致非法组合，应改为可辨识联合（Discriminated Union）并做 `never` 穷尽检查；
- **异步与数据语义**：缺失 `await` 的悬浮 Promise、循环内无依赖串行 `await` 瀑布流、`catch` 吞错或丢弃原始 `cause`、共享对象/数组就地修改造成隐式串味、`==` 隐式转换与 falsy-zero 误判。

## 3. Vue 3 / Nuxt

- **响应性完整性**：直接解构 `props` 或 `reactive` 对象/Pinia store 导致响应性静默丢失（未用 `toRefs`/`storeToRefs`，须结合 Vue 3.5+ 响应式解构配置确认）；
- **计算与侦听分工**：用 `watch` + 额外 `ref` 手动同步派生值，而非使用 `computed`；`watchEffect`/事件监听/定时器未在 `onUnmounted` 或 `onScopeDispose` 清理；
- **模板与数据流**：直接 mutate `props`；`v-for` 缺失稳定业务 `key` 或同元素混用 `v-if` 与 `v-for`；大对象无需深层追踪时误用深层 `reactive` 引发性能退化；
- **SSR 隔离（Nuxt）**：严禁在模块顶层放跨请求共享的可变状态（导致不同用户数据串台）；客户端专用 API（`window`/`document`）未隔离导致 hydration 不匹配。

## 4. Svelte（Svelte 5 Runes / Svelte 4）与 SvelteKit

- **版本范式统一**：确认项目是 Svelte 5 Runes（`$state`/`$derived`/`$effect`）还是 Svelte 4（`export let`/`$:`），禁止在同一组件混用两代响应模型；
- **派生与副作用边界**：用 `$effect` 同步可由 `$derived` 直接表达的派生状态（等同 React `useEffect` 反模式）；在 `$effect` 内修改其自身读取的响应状态引发无限循环；缺少 cleanup 返回函数清理订阅/定时器；
- **SvelteKit 边界**：`+page.ts` 与 `+page.server.ts` 混淆导致敏感密钥或服务端模块泄漏到客户端；在 `load` 之外滥用客户端请求制造瀑布流；模块顶层 store 在 SSR 下跨请求共享引发用户数据串台。

## 5. Angular

- **响应模型与变更检测**：优先对齐项目主版本范式（现代 Angular 优先 Standalone 组件、Signals 与 `OnPush`）；禁止在模板表达式中调用高开销或带副作用的函数（每次变更检测反复触发）；
- **RxJS 生命周期与防泄漏**：组件内手动 `.subscribe()` 缺失清理（未用 `async` pipe、`takeUntilDestroyed()` 或明确取消订阅）；嵌套 `.subscribe()` 回调地狱应改为高阶映射操作符（`switchMap` / `exhaustMap` / `concatMap` 按竞态语义选择）；
- **依赖注入与状态归属**：服务作用域错配（组件级状态错放 `providedIn: 'root'` 造成跨页串味或永不回收）。

## 6. SolidJS

- **细粒度响应性不丢失**：在组件顶层解构 `props` 或提前读取 signal 值（`const val = count()`）导致丢失响应式追踪（应保持 `props.x` 或用 `splitProps` / `mergeProps`）；
- **控制流与派生**：列表渲染用原生 `.map()` 替代 `<For>`/`<Index>` 导致 DOM 节点反复销毁重建；用 `createEffect` 同步本应由 `createMemo` 派生的状态；缺少 `onCleanup` 清理外部副作用。
