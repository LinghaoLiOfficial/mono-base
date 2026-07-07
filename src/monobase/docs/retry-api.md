# monobase.common.retry 模块 API 接口文档

本文档描述 `monobase.common.retry` 模块对外暴露的同步重试 API、参数、返回值、异常语义和典型调用方式。

`monobase.common.retry` 基于 `tenacity.Retrying` 封装，用于在业务函数边界显式启用重试。当前模块只提供同步重试能力，不封装项目级 `with` 或装饰器 API。

## 1. 公开对象总览

`monobase.common` 对外导出以下 retry 相关对象：

| 类型 | 名称 | 说明 |
| --- | --- | --- |
| 配置 | `RetryConfig` | 项目级同步重试配置 |
| 函数 | `get_retry()` | 使用简单参数创建 `tenacity.Retrying` |
| 函数 | `build_retrying()` | 使用 `RetryConfig` 创建 `tenacity.Retrying` |
| 函数 | `run_with_retry()` | 直接用重试策略执行一个业务函数 |

## 2. 类型约定

### 2.1 ExceptionType

```python
ExceptionType = type[BaseException] | tuple[type[BaseException], ...]
```

`ExceptionType` 用于指定哪些异常可以触发重试。

示例：

```python
TimeoutError
(TimeoutError, ConnectionError)
```

只有匹配 `exception` 的异常才会重试。不匹配的异常会直接向外抛出。

## 3. 配置接口

### 3.1 RetryConfig

```python
RetryConfig(
    max_attempts: int = 3,
    wait_seconds: float = 1.0,
    reraise: bool = True,
)
```

参数说明：

| 参数 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `max_attempts` | 否 | `3` | 最大尝试次数，包含第一次调用 |
| `wait_seconds` | 否 | `1.0` | 每次失败后的固定等待秒数 |
| `reraise` | 否 | `True` | 最后一次仍失败时是否重新抛出原异常 |

配置校验：

- `max_attempts < 1` 时抛出 `ValueError`
- `wait_seconds < 0` 时抛出 `ValueError`

示例：

```python
from monobase.common import RetryConfig

retry_config = RetryConfig(max_attempts=3, wait_seconds=1)
```

## 4. 函数接口

### 4.1 get_retry

```python
get_retry(
    exception: ExceptionType,
    *,
    max_attempts: int = 3,
    wait_seconds: float = 1.0,
    reraise: bool = True,
) -> tenacity.Retrying
```

作用：

- 快速创建一个原生 `tenacity.Retrying` 执行器
- 使用 `stop_after_attempt(max_attempts)` 控制最大尝试次数
- 使用 `wait_fixed(wait_seconds)` 控制固定等待时间
- 使用 `retry_if_exception_type(exception)` 控制可重试异常

示例：

```python
from monobase.common import get_retry

retrying = get_retry(TimeoutError, max_attempts=3, wait_seconds=1)
result = retrying(call_remote_service, "SKU-001")
```

适用场景：

- 同一个业务流程需要复用同一个 `Retrying`
- 调用方希望保留 tenacity 原生能力
- 后续要接入 tenacity 的高级 hook 或统计信息

### 4.2 build_retrying

```python
build_retrying(
    exception: ExceptionType,
    *,
    config: RetryConfig | None = None,
) -> tenacity.Retrying
```

作用：

- 根据项目级 `RetryConfig` 创建原生 `tenacity.Retrying`
- 当 `config=None` 时使用 `RetryConfig()` 默认配置

示例：

```python
from monobase.common import RetryConfig, build_retrying

retrying = build_retrying(
    (TimeoutError, ConnectionError),
    config=RetryConfig(max_attempts=5, wait_seconds=0.5),
)
result = retrying(call_remote_service)
```

### 4.3 run_with_retry

```python
run_with_retry(
    func: Callable[..., T],
    *args: Any,
    exception: ExceptionType = Exception,
    config: RetryConfig | None = None,
    **kwargs: Any,
) -> T
```

作用：

- 使用重试策略直接执行一个业务函数
- 自动把 `*args` 和 `**kwargs` 传给 `func`
- 返回 `func` 成功执行后的返回值

示例：

```python
from monobase.common import RetryConfig, run_with_retry

result = run_with_retry(
    call_remote_service,
    "SKU-001",
    region="cn",
    exception=TimeoutError,
    config=RetryConfig(max_attempts=3, wait_seconds=1),
)
```

推荐场景：

- 业务调用点只需要执行一次重试包装
- 希望调用处清晰表达“这里允许重试”
- 不需要直接操作 `tenacity.Retrying`

## 5. 异常语义

默认 `reraise=True`。如果所有尝试都失败，最终会重新抛出最后一次业务函数产生的原异常。

示例：

```python
from monobase.common import RetryConfig, run_with_retry


def always_failed():
    raise TimeoutError("temporary failure")


run_with_retry(
    always_failed,
    exception=TimeoutError,
    config=RetryConfig(max_attempts=3, wait_seconds=0),
)
```

上述调用会尝试 3 次，最后仍然抛出 `TimeoutError`。

如果业务函数抛出的异常不匹配 `exception`，不会重试：

```python
run_with_retry(
    always_failed,
    exception=ConnectionError,
    config=RetryConfig(max_attempts=3, wait_seconds=0),
)
```

如果 `always_failed()` 抛出的是 `TimeoutError`，上面的调用会直接抛出，不会重试。

## 6. 业务示例

业务式检查脚本位于：

```text
examples/common/check_retry.py
```

运行：

```bash
uv run python examples/common/check_retry.py
```

脚本模拟一个外部库存服务：

- 第一个示例使用 `run_with_retry()`，前两次失败，第 3 次成功
- 第二个示例使用 `get_retry()`，第一次失败，第 2 次成功

## 7. 使用边界

推荐在业务函数边界显式使用 retry，而不是在底层工具函数中默认重试。

适合重试的场景：

- 网络超时
- 临时连接失败
- 服务端临时不可用
- HTTP 429 或 5xx 等可恢复错误

不建议重试的场景：

- 输入参数校验失败
- 输出 schema 校验失败
- 鉴权失败，例如 401 或 403
- 非幂等写操作，除非业务层已经处理幂等键
- 已经开始消费的 streaming 响应

## 8. 关于 with 和装饰器

当前项目没有封装项目级 `with` 或 `@retryable` 装饰器 API。

推荐优先使用：

```python
run_with_retry(...)
```

或：

```python
retrying = get_retry(...)
result = retrying(...)
```

原因是 retry 是否安全通常取决于业务上下文，例如操作是否幂等、是否会重复计费、是否允许重复写入、整体耗时是否可接受。函数式调用可以让业务代码在调用点明确表达重试决策。

后续如果出现“某类函数永远应该使用同一套重试策略”的稳定需求，可以在当前模块之上继续增加项目级装饰器。
