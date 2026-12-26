# Stack Pack · Systems & High-Concurrency Languages (Go / Rust / C / C++)

由 [Language & Framework Idioms](language-framework-idioms.md) 按技术栈画像按需加载。仅启用与受影响代码实际匹配的区块，严禁跨版本误报。

## 1. Go

- **并发与资源生命周期**：
  - goroutine 无明确退出路径（未监听 `ctx.Done()` 或关闭信号、向无缓冲 channel 发送且无人接收永久阻塞）；
  - 忘记 `defer cancel()`、`defer rows.Close()`、`defer resp.Body.Close()`，或在 `for` 循环体内直接 `defer` 导致资源直到函数返回才释放；
  - 并发读写 map、拷贝 `sync.Mutex`/`sync.WaitGroup` 或含锁结构体值、未同步访问共享变量。
- **错误与控制流惯用法**：
  - 静默丢弃 `err`（包括 `Close()` 写路径错误）；
  - 用字符串拼接替代 `fmt.Errorf("...: %w", err)` 破坏调用方 `errors.Is`/`errors.As` 判定；
  - 在可恢复业务错误路径滥用 `panic`/`recover` 替代显式错误返回。
- **类型、内存与结构设计**：
  - 写入未初始化的 `nil` map；slice `append` 共享底层数组意外覆盖调用方数据（未用三索引切片限制容量或拷贝）；
  - 把 `context.Context` 存进结构体字段而非显式作为函数首参传递；
  - 在实现侧预定义庞大无用接口而非由消费侧按需定义小接口；
  - **版本边界**：仅在 `go.mod` `< 1.22` 时核查 `for` 循环变量闭包捕获；`>= 1.22` 严禁误报该陷阱。

## 2. Rust

- **可靠性与错误处理**：
  - 生产路径滥用 `.unwrap()` / `.expect()` 制造可由外部输入、网络或边界数据触发的 panic（应返回 `Result`/`Option` 并用 `?` 传播带上下文的错误，仅对编译期/上游已证明不可失败的不变量说明理由）；
  - 忽略 `#[must_use]` 返回值或吞掉 `Err` 静默继续。
- **所有权与性能范式**：
  - 用满屏 `.clone()`、`Box::leak` 或全局 `Arc<Mutex<...>>` 掩盖生命周期与所有权设计混乱（能借用 `&T` / `Cow` / 调整数据归属时不盲目克隆）；
  - 过度拆分微小抽象或滥用动态分发 `dyn Trait` 遮蔽静态类型保证。
- **异步并发与 `unsafe` 边界**：
  - `async` 函数中跨越 `.await` 点持有 `std::sync::MutexGuard`（或非异步锁）导致死锁或阻塞执行器；在 Tokio/async 执行器线程中执行同步阻塞 IO 或长 CPU 计算（应交 `spawn_blocking` / 专用线程池）；
  - 任何 `unsafe` 块缺少精确 `// SAFETY:` 不变量证明，或未核实该前置条件对所有调用路径成立。

## 3. C / C++

- **所有权、RAII 与内存安全**：
  - 现代 C++（C++14+）中滥用裸 `new`/`delete` 与手动 `malloc`/`free` 管理资源而非 RAII / `std::unique_ptr` / 容器（异常路径或早返回必泄漏）；
  - 悬垂指针、悬垂引用（返回局部变量引用、持有失效容器迭代器/引用、`std::string_view` 指向临时对象）；
  - 缓冲区越界、未初始化变量读取、有符号整数溢出、空指针解引用、违反严格别名规则等未定义行为（UB）。
- **对象模型与拷贝/移动语义**：
  - 自定义资源管理类违背 Rule of 0 / Rule of 3 / Rule of 5（只写了析构函数却漏写/禁拷贝构造与拷贝赋值，导致双重释放 Double Free）；
  - `std::move` 后继续读取已移出对象的依赖值；按值传递大对象引发隐式深拷贝或意外对象切片（Object Slicing）；基类多态析构函数非 `virtual`。
- **并发与构建卫生**：
  - 多锁获取顺序不一致导致死锁；数据竞争（非原子跨线程读写共享状态）；锁内调用未知回调或慢 IO；
  - 头文件中使用 `using namespace ...` 污染全局命名空间、滥用无括号/带副作用的函数式宏替代 `constexpr`/内联函数。
