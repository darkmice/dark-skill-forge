# Stack Pack · Managed / Scripting Backends & Data Layer

由 [Language & Framework Idioms](language-framework-idioms.md) 按技术栈画像按需加载。仅启用与受影响代码实际匹配的区块，不跨栈、不跨版本误报。

## 1. Node.js / Deno / Bun（服务端运行时）

- **事件循环与并发健康**：请求路径中出现同步阻塞 API（`fs.*Sync`、`crypto.pbkdf2Sync`、大 JSON/正则回溯或 CPU 密集循环）堵死单线程事件循环；大文件/大响应未走流式（Stream）或未处理背压（`pipeline`）导致内存暴涨 OOM；
- **Promise、类型与生命周期**：未捕获的 floating Promise / `unhandledRejection`；TypeScript 后端中新增 `any`、双重强转 `as unknown as T`、无守卫 `!` 断言或用多个独立布尔字段表示互斥态而非可辨识联合；长生命周期对象上反复注册 `EventEmitter` 监听、定时器或连接未清理导致内存泄漏；`AbortSignal` / 请求取消未向下游透传；
- **请求隔离与配置**：在模块顶层缓存含请求/用户上下文的可变对象导致并发请求串台；混用 CJS/ESM 边界引发隐式循环依赖或双实例单例；进程退出未优雅关闭连接池与在途任务。

## 2. Python（含 FastAPI / Django / asyncio）

- **语言经典陷阱**：可变默认参数（`def f(x=[])`）、`dataclass` 可变默认值未用 `field(default_factory=...)`、循环变量延迟绑定闭包；
- **异步与并发模型**：在 `async def` 协程内执行阻塞文件/网络/同步数据库驱动（如 `requests`、同步 ORM）或 CPU 密集操作堵死事件循环（FastAPI 中须区分同步线程池路径与真异步路径）；`asyncio.create_task` 未保留强引用被 GC 提前回收或未处理异常；裸 `except:` 或 `except BaseException:` 误吞 `asyncio.CancelledError` / `KeyboardInterrupt`；
- **资源、异常与分层**：文件/锁/连接/会话未用 `with`/`async with`；宽泛 `except Exception:` 吞掉业务错误或重抛丢弃异常链（未用 `raise ... from err`）；路由视图/控制器堆砌全部领域逻辑形成上帝函数；核心契约滥用无类型嵌套 `dict` 替代 Pydantic / `TypedDict` / `dataclass`。

## 3. .NET / C#（含 ASP.NET Core / EF Core）

- **异步防死锁与取消**：除顶层 UI 事件外严禁 `async void`（异常无法被调用方捕获、直接崩进程）；严禁同步阻塞异步任务（`.Result` / `.Wait()` / `.GetAwaiter().GetResult()` 在同步上下文或线程池高压下引发死锁与线程池饥饿）；IO/HTTP/DB 调用漏传 `CancellationToken`；
- **资源与网络池化**：`IDisposable` / `IAsyncDisposable`（流、数据库连接、事务、定时器）缺失 `using` / `await using`；在热路径频繁 `new HttpClient()` 导致套接字耗尽（`SOCKET_EXHAUSTION`）与 DNS 缓存不刷新（应使用 `IHttpClientFactory` 或规范复用的静态/注入实例）；
- **DI 生命周期与 ORM**：排查 Captive Dependency（`Singleton` 服务注入 `Scoped` 服务如 `DbContext` 导致跨请求状态污染或线程不安全崩溃）；EF Core 只读查询漏用 `AsNoTracking()`、延迟加载/循环查询引发 N+1、把 `IEnumerable` 当 `IQueryable` 造成全表拉到内存再过滤；避免 `async` 中随意 `Task.Run` 伪异步消耗线程池。

## 4. Java / Kotlin（含 Spring / 协程）

- **资源与空安全**：IO/连接/锁未用 `try-with-resources`（Java）或 `.use {}`（Kotlin）；无前置证明直接调用 `Optional.get()` 或 Kotlin `!!` 强制非空触发运行时异常；重写 `equals` 未同步重写 `hashCode` 破坏哈希集合；
- **并发与 Kotlin 协程**：Kotlin 禁止滥用 `GlobalScope` 破坏结构化并发与取消传播；捕获广义 `Exception`/`Throwable` 时未重新抛出 `CancellationException` 导致协程无法取消；阻塞 IO 误跑在 `Dispatchers.Default` / `Main` 而非 `Dispatchers.IO`；Java 共享可变字段缺少同步/不可变设计或虚拟线程（Java 21+）内 `synchronized` 长时间固定载体线程（按实际 JDK 版本确认）；
- **框架与事务边界（Spring / JPA）**：`@Transactional` 同类内部自调用（self-invocation）绕过代理导致事务静默失效；事务内夹带外部 HTTP/RPC/慢 IO 长时间占锁与连接池；Controller/Service 退化为贫血上帝类；JPA 实体直接暴露为 API 响应导致懒加载异常、过度序列化或敏感字段泄漏。

## 5. SQL / ORM 跨栈数据层

- **查询退化与无界风险**：循环内逐条查询（N+1）、列表/导出接口无分页上限或 `SELECT *` 拉取大字段、在索引列上包裹函数或前导通配符导致索引失效全表扫描；
- **事务与迁移边界**：长事务包裹非数据库外部调用、缺少乐观锁/悲观锁或唯一约束导致并发竞态双写、在线大表 DDL/回填迁移未评估锁表与向后兼容（先扩后缩）。
