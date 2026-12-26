# Stack Pack · Native Client & Embedded / Game Scripting (Swift / Flutter / Lua)

由 [Language & Framework Idioms](language-framework-idioms.md) 按技术栈画像按需加载。仅启用与受影响代码实际匹配的区块，不跨平台、不跨版本误报。

## 1. Swift / SwiftUI（iOS / macOS）

- **内存管理与所有权**：
  - 逃逸闭包（异步回调、观察者、Timer、Combine `sink`）捕获 `self` 未评估强引用循环（缺失 `[weak self]` 或错误延长生命周期）；delegate 属性未声明为 `weak`；
- **并发与主线程安全**：
  - 在后台线程更新 UIKit / AppKit / SwiftUI 可观察状态（缺失 `@MainActor` 或主队列切换）；
  - 非结构化 `Task { ... }` 脱离视图/对象生命周期运行且未保存句柄在消失时 `cancel()`；结合项目 Swift 5 vs Swift 6 严格并发模式核查 `Sendable` 与共享可变状态隔离。
- **空安全与 SwiftUI 状态归属**：
  - 生产路径滥用强制解包 `!`、`as!`、`try!` 将可恢复错误变成直接闪退；
  - SwiftUI 中误把视图持有的模型声明为 `@ObservedObject` 而非 `@StateObject`（或在 `@Observable` 下误放外部引用）导致每次父视图刷新重建对象、丢失状态；在 `body` 计算属性内触发副作用、网络请求或昂贵同步计算。

## 2. Flutter / Dart

- **Widget 树与重建纪律**：
  - 在 `build()` 方法内触发网络请求、状态修改、新建 `Controller`/`Future` 导致反复重触发与卡顿；
  - 顶层 `StatefulWidget` 滥用大范围 `setState` 导致无关重子树整页重建；缺失 `const` 构造函数或合理拆分导致高频动画/滚动掉帧；
- **资源释放与异步上下文**：
  - `TextEditingController`、`AnimationController`、`ScrollController`、`FocusNode`、`StreamSubscription` 未在 `dispose()` 中成对释放；
  - 跨 `await` 异步边界后直接使用 `BuildContext`（导航、弹 SnackBar/Dialog）前未校验 `context.mounted`（或 `State.mounted`）；
  - 忽略 Dart 空安全滥用 `!` 断言，或把大量业务逻辑与 IO 塞进 Widget 层形成上帝页面。

## 3. Lua（OpenResty / Nginx、游戏引擎 Unity·Roblox·Cocos、Neovim / 嵌入脚本）

- **作用域与全局表污染（最高频屎山源）**：
  - 变量或辅助函数漏写 `local` 静默泄漏到全局表 `_G`（跨文件互相覆盖、并发/多实例串台、难以追踪的随机 bug）；
- **Table 与数组语义陷阱**：
  - 数组部分塞入 `nil` 形成稀疏空洞，导致长度运算符 `#t` 结果未定义、`ipairs` 提前截断或 `table.concat` 报错；
  - 混淆 1-based 下标与 0-based 偏移；依赖 `pairs()` 的无序遍历产出确定性结果（序列化、缓存键、网络同步、测试断言）。
- **性能与 GC 抖动（热路径/帧循环/网关）**：
  - 在游戏每帧 `Update`/`Tick` 或网关每请求热路径中频繁创建临时 table、闭包或用 `..` 在循环内拼接长字符串（应复用 buffer / 使用 `table.concat` / 缓存模块方法为 `local`）；
- **运行宿主隔离与错误处理**：
  - **OpenResty / Nginx**：严禁在模块顶层共享可变的 per-request table（多并发协程共享同一 worker 导致不同用户请求串台）；严禁把 `ngx.ctx` 跨内部重定向或误当进程级缓存；阻塞系统调用（如 `os.execute` / 阻塞 socket）会卡死整个 Nginx worker；
  - **游戏 / 宿主嵌入**：绑定到 C/C++/C#/引擎侧的回调、事件监听、定时器或句柄在对象销毁/场景卸载时未解绑导致内存泄漏或悬空回调报错；忽略 `pcall`/`xpcall` 的 `ok, err` 返回值或吞掉脚本异常。
