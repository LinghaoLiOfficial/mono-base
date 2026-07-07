# Logging API 文档

本文档说明 `monobase.common.logging` 提供的通用日志初始化能力。

## 1. 公开对象

- `LoggingConfig`：日志系统初始化配置。
- `configure_logging()`：按配置初始化 Loguru sink，并拦截指定标准库 logger。
- `InterceptHandler`：将 Python 标准 `logging` 日志转发给 Loguru。

## 2. LoggingConfig

```python
from monobase.common import LoggingConfig
```

常用参数：

- `level`：日志等级，默认 `"INFO"`。
- `env`：运行环境，默认 `"dev"`；当 `env == "prod"` 且未显式指定 `serialize_console` 时，控制台输出会使用 Loguru JSON 序列化。
- `log_to_console`：是否输出到控制台，默认 `True`。
- `log_to_file`：是否输出到文件，默认 `False`。
- `file_path`：日志文件路径；当 `log_to_file=True` 时必填。
- `max_size_mb`：普通日志文件切割大小，默认 `10`。
- `backup_days`：普通日志保留天数，默认 `7`。
- `error_file_level`：错误日志文件最低等级，默认 `"WARNING"`。
- `error_max_size_mb`：错误日志文件切割大小，默认 `10`。
- `error_backup_days`：错误日志保留天数，默认 `30`。
- `intercept_loggers`：需要被接管的标准库 logger 名称，默认包含 `uvicorn`、`uvicorn.access`、`uvicorn.error` 和 `fastapi`。

## 3. configure_logging()

```python
from pathlib import Path

from loguru import logger

from monobase.common import LoggingConfig, configure_logging

configure_logging(
    LoggingConfig(
        level="INFO",
        env="dev",
        log_to_file=True,
        file_path=Path("logs/app.log"),
    )
)

logger.info("service started")
```

调用后会：

- 移除 Loguru 默认 handler。
- 按配置添加控制台 sink。
- 在 `log_to_file=True` 时添加普通日志文件和 `.error.log` 错误日志文件。
- 使用 `InterceptHandler` 接管标准库 logging 的根配置。
- 替换 `intercept_loggers` 中指定 logger 的 handler。

## 4. 标准库日志拦截

```python
import logging

from monobase.common import configure_logging

configure_logging()

logging.getLogger("uvicorn.error").warning("server warning")
```

上面的标准库日志会被转发到 Loguru，便于 FastAPI、Uvicorn 这类依赖标准 logging 的框架统一输出。

## 5. 使用边界

日志模块只负责日志基础设施初始化，不负责定义业务日志字段、告警规则或每个服务的保留策略。建议把业务日志规范放在项目文档中，把具体参数交给应用启动配置。
