# Motion (`motion.dev` v12) React 工程化动效实战手册

> 当交互涉及**可中断物理弹簧、跨元素共享形变（FLIP `layoutId`）、挂载/卸载编排（`AnimatePresence`）或零重渲染高频连续数值（`useMotionValue`）**时，统一采用 [`motion`](https://motion.dev/)（`motion/react` + `motion/react-m`），彻底替代手写脆弱的 `ResizeObserver` / `offsetTop` 滑块计算与僵硬 CSS 关键帧。

---

## 1. 动效引擎分工决策矩阵（绝不滥用、绝不内耗）

| 场景 | 首选引擎 | 理由 |
| :--- | :--- | :--- |
| 颜色/描边/微弱背景 hover、纯 CSS 滚动渐隐蒙层（`animation-timeline: scroll()`）、原生 Top-Layer Tooltip | **Modern CSS** | 零 JS 运行时开销，浏览器合成器直出 |
| 双向明/暗主题光谱光幕、单屏主 CTA 液态折射 | **WebGL2 (`liquid-glass`)** | 片元着色器 `< 0.15ms/帧`，视觉维度超越 DOM |
| **共享元素滑块**（`SegmentedControl` / `Tabs` / 侧栏激活卡 / `CommandPalette` 滑动高亮） | **Motion `layoutId` + `<LayoutGroup>`** | 真 FLIP 投影 + 可中断物理弹簧动量保持 + 自动圆角反畸变 |
| **进出场与列表重排**（堆叠 `Toast`、右侧 `InspectorPane`、条件显隐工具按钮） | **Motion `AnimatePresence mode="popLayout"` + `layout`** | 卸载前保活离场 + 兄弟元素丝滑补位不跳帧 |
| **物理按压 / 进度条 / 高频指针追踪 / 滚动联动** | **Motion `m.*` + `useMotionValue` + `useSpring` + `scaleX`** | 绕过 React 重渲染周期，120Hz 合成层直驱 |

---

## 2. 极速瘦身铁律：`LazyMotion` + `strict` + 异步特征分包（`~4.6 kB` 首屏）

**严禁直接写 `import { motion } from 'motion/react'` 或已废弃的 `framer-motion`！** 直接导入 `motion` 会把 `34 kB+` 同步打包进首屏。生产项目强制遵循三件套：

### 2.1 `domAnimation` vs `domMax` 精确边界
- **`domAnimation`（~15 kB）**：基础 `animate`、`variants`、`AnimatePresence` 离场、基础手势（`whileHover` / `whileTap` / `whileFocus`）。
- **`domMax`（~25 kB）**：包含 `domAnimation` 全部能力 + **布局投影动画（`layout` / `layoutId`）**、拖拽（`drag`）与平移手势。只要使用了 `layout` 或 `layoutId`，**必须加载 `domMax`**（否则 `layoutId` 会静默不触发动画！）。

### 2.2 异步懒加载 + `strict` 零逃逸守卫 + 全局无障碍降级
```ts
// src/lib/motion-features.ts（独立异步 chunk，零阻塞首屏水合）
import { domMax } from 'motion/react'
export default domMax
```

```tsx
// src/components/ui/motion.tsx（Layer 0 统一入口）
import * as React from 'react'
import { LazyMotion, MotionConfig } from 'motion/react'
import * as m from 'motion/react-m'

const loadMotionFeatures = () => import('@/lib/motion-features').then((mod) => mod.default)

export const MOTION_SPRING = {
  /** 分段器、侧栏激活卡、指令面板高亮：利落跟手、几乎零回弹 */
  snappy: { type: 'spring', visualDuration: 0.22, bounce: 0.08 } as const,
  /** 检视器、抽屉、进度条填充：温润阻尼、沉稳专业 */
  gentle: { type: 'spring', visualDuration: 0.30, bounce: 0.04 } as const,
  /** 按钮/开关微触觉反馈 */
  tactile: { type: 'spring', visualDuration: 0.16, bounce: 0.15 } as const,
  /** 堆叠通知 Toast 进出场与重排 */
  toast: { type: 'spring', visualDuration: 0.28, bounce: 0.12 } as const,
}

export function AppMotionProvider({ children }: { children: React.ReactNode }) {
  return (
    <LazyMotion features={loadMotionFeatures} strict>
      <MotionConfig reducedMotion="user" transition={MOTION_SPRING.snappy}>
        {children}
      </MotionConfig>
    </LazyMotion>
  )
}

export { m }
export { AnimatePresence, LayoutGroup, useMotionValue, useSpring, useTransform } from 'motion/react'
```

- **`strict` 的价值**：一旦有人在子树内误用重型 `<motion.div>`，运行时立即报错拦截，确保全仓 100% 走轻量化 `<m.div>`。
- **`reducedMotion="user"` 的价值**：自动跟随操作系统「减弱动态效果」，自动关闭空间位移/布局动画，同时保留柔和的 `opacity` 淡入淡出。
- **构建分包与 0 环 DAG 铁律（Vite 8 / Rolldown · 已纳入 `G11` 门禁）**：
  1. 在 `vite.config.ts` 的 `codeSplitting.groups` 中将 `motion`/`framer-motion`/`motion-dom`/`motion-utils` 收口到**单个** `vendor-motion` chunk（严禁把 `framer-motion/dist/es/*` 内部子目录硬拆成多个手动 chunk，否则类继承跨循环 chunk 初始化会触发 `Class extends value undefined` 崩溃）；
  2. `vendor-react` 正则必须锚定包根目录 `/\/(?:node_modules|@)\/(react|react-dom|scheduler)\//`（严禁裸写 `/\/(react|react-dom|scheduler)\//`，否则在 pnpm 下会误吞 `@floating-ui/react-dom` 造成 `vendor-react → ui → vendor-motion → vendor-react` 循环依赖）；
  3. 保持默认 `includeDependenciesRecursively: true`，并在构建门禁校验 `dist/client/assets` 与 `dist/server/assets` 全部静态导入（含 `from "./..."` 与裸副作用 `import "./..."`）满足 **0 环 DAG + 0 `vendor-* → app` 反向依赖**。

---

## 3. 感知弹簧 API：`visualDuration` + `bounce`（告别玄学 `stiffness/damping`）

Motion v12 原生支持基于感知时长的弹簧配置：
- `visualDuration`（秒）：人眼感知到动画「落定」的时间（工作台微交互 `0.18–0.24s`，面板/抽屉 `0.26–0.32s`）；
- `bounce`（`-1` ~ `1`）：`0` 为临界阻尼无回弹，专业工具/企业控制台严格控制在 **`0.04 ~ 0.15`**，避免果冻乱晃显得廉价。

---

## 4. 共享元素 FLIP 实战铁律（`layoutId` + `<LayoutGroup>` + 反畸变）

### 4.1 强制 `<LayoutGroup id={useId()}>` 作用域隔离
**绝不在没有 `<LayoutGroup>` 包裹的复用组件中使用固定字符串 `layoutId`**！如果同页出现两个 `SegmentedControl`，未隔离的 `layoutId="indicator"` 会导致指示器跨组件满屏乱飞。

```tsx
const groupId = React.useId()
return (
  <LayoutGroup id={groupId}>
    {options.map((opt) => (
      <button key={opt.key} className="relative">
        {active ? (
          <m.span
            layoutId="seg-indicator"
            layoutDependency={value}
            style={{ borderRadius: 7 }} // 必须内联 borderRadius，触发 Motion 逆向缩放反畸变！
            transition={MOTION_SPRING.snappy}
            className="absolute inset-0 z-0 bg-[var(--surface-elevated)]"
          />
        ) : null}
        <span className="relative z-10">{opt.label}</span>
      </button>
    ))}
  </LayoutGroup>
)
```

### 4.2 四条必守 FLIP 性能与保真技巧
1. **内联 `style={{ borderRadius }}` 消除圆角拉伸**：FLIP 动画底层通过 `scaleX/scaleY` 缩放形变，**只有内联在 `style` 上的 `borderRadius` 才会被 Motion 自动注入逆向圆角修正**；纯 Tailwind `rounded-[8px]` 在大幅尺寸变化时会短暂拉伸。
2. **`layoutDependency={activeKey}`**：阻止无关 React 重渲染（如父级状态刷新、轮询更新）触发无意义的 DOM 布局重测。
3. **`layoutScroll` 滚动容器补偿**：凡是包含 `layout` / `layoutId` 子项的可滚动容器（如侧栏 `NavBody`、`CommandPalette` 列表），必须在滚动容器上显式标注 `<m.div layoutScroll>`，否则滚动后的共享元素会错位跳变。
4. **`layout="position"` 防止文字压扁**：当图标旁边的文字或按钮需要随兄弟元素增删平移时，使用 `layout="position"`（只做 `translate`，不做 `scale`），文字永远清晰不变形。

---

## 5. 离场编排与零跳帧重排：`AnimatePresence mode="popLayout"`

- **`Toast` 通知堆栈**：使用 `<AnimatePresence mode="popLayout" initial={false}>`，配合每条 Toast 的 `<m.div layout style={{ borderRadius: 14 }} ...>`；中间任意一条关闭时立即脱离文档流做退场，下方 Toast 以物理弹簧丝滑顶上，零生硬瞬移。
- **工具条条件按钮（如「重置筛选」）**：用 `<AnimatePresence mode="popLayout">` 包裹，出现/消失不挤跳相邻控件。
- **自定义子组件契约**：`mode="popLayout"` 的直接子组件若为自定义 React 组件，必须使用 `React.forwardRef` 透传 DOM ref（或直接以 `<m.div>` 作为直接子元素）。
- **SSR / 首屏防抖**：对路由持久壳层与已存在列表使用 `initial={false}`，防止首次水合时整页重新播放进场动画。

---

## 6. 零 React 重渲染 120Hz 通道：`useMotionValue` + `useSpring` + GPU 属性

- **进度条 / 配额条禁止过渡 `width`**：`transition: width` 每帧触发回流；改用 `<m.div initial={{ scaleX: 0 }} animate={{ scaleX: ratio }} style={{ originX: 0 }} transition={MOTION_SPRING.gentle} />`，100% 走 GPU 合成层 `transform`。
- **高频交互零 `useState`**：鼠标追踪、拖拽偏移、滚动进度一律用 `useMotionValue` + `useSpring` `.set()` 直驱 DOM，禁止 `onPointerMove` 调 `setState`。
- **离屏节能**：后台循环动画结合 `usePageInView()` 在浏览器切出标签页时自动暂停。

---

## 7. 门禁拦截反例（已纳入 `G10` 静态门禁）

| 反例 | 危害 | 正确写法 |
| :--- | :--- | :--- |
| `import { motion } from 'framer-motion'` 或 `motion.div` | 拖入 `34 kB+` 全量同步运行时，违背 `<LazyMotion strict>` | `import * as m from 'motion/react-m'` + `<LazyMotion features={loadDomMax} strict>` |
| `LazyMotion` 使用 `domAnimation` 却写 `layoutId` | `layoutId` 静默失效，没有任何动画 | 需要 `layout`/`layoutId` 时必须使用异步 `domMax` |
| 缺少 `<MotionConfig reducedMotion="user">` | 违反 WCAG 2.3.3 动效无障碍规范 | 应用根节点强制包 `<MotionConfig reducedMotion="user">` |
| `layoutId` 元素不套 `<LayoutGroup id>` | 同页多实例组件滑块跨区域乱飞 | 每个复用组件内部用 `useId()` 隔离 `<LayoutGroup>` |
| 过渡 `width`/`height`/`top`/`left` | 触发每帧 Layout 回流掉帧 | 改用 `scaleX`/`scaleY`/`x`/`y` 或 Motion `layout` FLIP |
