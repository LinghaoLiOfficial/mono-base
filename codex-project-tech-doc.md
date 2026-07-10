# 项目技术文档

## 概览

本仓库当前采用 `src` layout，顶层包为 `monobase`，用于承载多个可复用的 Python 后端通用功能模块。项目环境使用 `uv` 管理，并已固定到 Python 3.12。当前已实现 `monobase.llm` 大模型 API 调用模块，以及 `monobase.common` 和 `monobase.db` 基础设施模块。

LLM 模块支持两类模型：

- 文本/对话模型：通过 OpenAI-compatible 的 `chat/completions` 请求格式调用。
- 向量模型：通过 OpenAI-compatible 的 `embeddings` 请求格式调用。

Prompt 模板从文件系统目录加载，模板语法使用 Jinja2；文本模型调用的输入变量和结构化输出都使用 JSON Schema 校验。

## 架构

- `LLMConfig`：集中管理运行时 API 配置，包括 base URL、API key、模型名称、模型类型、streaming、thinking 模式、timeout、生成参数和可扩展的 `extra_params`。
- `PromptTemplate`：表示一个 Jinja2 模板、输入 JSON Schema 和输出 JSON Schema，负责在渲染前校验 prompt 输入变量，并使用预编译的 `jsonschema.Draft202012Validator` 与 `FormatChecker` 校验解析后的模型输出。
- `PromptFactory`：加载包含 `prompt.j2`、`input_schema.json` 和 `output_schema.json` 的 prompt 目录。
- `BaseLLMClient`：提供共享的 HTTP 配置和 client 生命周期行为。
- `TextLLMClient`：渲染 prompt 或接收原始 messages，调用 chat completions；非流式路径使用普通 `httpx.Client.post()`，streaming 路径使用 `httpx.Client.stream()` 消费 OpenAI-compatible SSE chunk；支持 `enable_thinking`，在非流式且使用模板时解析 JSON 输出并按模板 schema 校验。
- `EmbeddingLLMClient`：调用 embeddings，支持单个字符串或字符串列表输入，并按 API 返回的 index 顺序返回向量。
- `LLMClientFactory`：根据 `ModelType.TEXT` 或 `ModelType.EMBEDDING` 选择具体 client。
- `SQLDatabaseConfig`：关系型数据库连接配置，封装 SQLAlchemy engine/session 常用参数，并通过 `async_mode` 决定同步或异步连接。
- `BaseAsyncSQLRepo` / `BaseSyncSQLRepo`：通用 SQLAlchemy CRUD repo，提供 `get`、`get_by`、`get_multi`、`get_multi_by`、`get_multi_by_in`、`count`、`exists`、`create`、`create_multi`、`update` 和 `delete`。
- `AsyncMySQLRepo` / `SyncMySQLRepo`：使用 MySQL dialect 的 `ON DUPLICATE KEY UPDATE` 实现同步或异步 `upsert` 和 `upsert_multi`。
- `AsyncPostgresRepo` / `SyncPostgresRepo`：使用 PostgreSQL dialect 的 `ON CONFLICT DO UPDATE` 实现同步或异步 `upsert` 和 `upsert_multi`，支持配置 `conflict_fields`。
- `create_sql_repo()`：按 `dialect` 和 `async_mode` 参数创建对应 SQL repo；旧的 `BaseSQLRepo`、`MySQLRepo`、`PostgresRepo` 保持为异步别名。
- `AsyncNeo4jRepo` / `SyncNeo4jRepo`：基于 Neo4j driver 的通用 repo，提供 Cypher 执行、节点查询、节点创建/merge/更新/删除和关系创建。
- `create_neo4j_repo()`：按 `async_mode` 参数创建同步或异步 Neo4j repo。

## 关键文件和目录

- `src/monobase/__init__.py`：项目顶层 Python 包入口，后续通用模块统一挂载在 `monobase.*` 下。
- `src/monobase/common/env.py`：基础环境变量加载工具，封装 `python-dotenv`，支持显式加载 `.env` 文件或从指定路径向上查找项目 `.env`。
- `src/monobase/common/ids.py`：字符串 ID 生成工具，提供 `IDGenerator.create_uuid4()` 和基于外部 Snowflake 迭代器的 `create_snowflake()`。
- `src/monobase/common/logging.py`：通用日志初始化工具，基于 Loguru 提供 `LoggingConfig`、`configure_logging()` 和标准库 logging 拦截。
- `src/monobase/common/retry.py`：通用同步重试工具，封装 `tenacity.Retrying`，提供 `RetryConfig`、`get_retry()`、`build_retrying()` 和 `run_with_retry()`，供业务函数边界显式启用重试。
- `src/monobase/db/`：通用数据库访问包，包含 `relational.py`、`sql.py`、`neo4j.py` 和 `exceptions.py`。
- `src/monobase/db/relational.py`：SQLAlchemy 同步/异步 engine/session factory 创建工具，以及事务型 `session_scope()`、`async_session_scope()`、`sync_session_scope()`。
- `src/monobase/db/sql.py`：关系型数据库通用 repo，包含同步/异步基础 repo、MySQL/PostgreSQL repo、`create_sql_repo()` 和 schema 转 dict 工具。
- `src/monobase/db/neo4j.py`：Neo4j 同步/异步 driver 配置、driver 创建、`create_neo4j_repo()` 和通用图数据库 repo。
- `docs/db-api.md`：`monobase.db` 模块 API 接口文档，覆盖 MySQL、PostgreSQL、Neo4j 的同步/异步基础用法、公开对象和 upsert 语义。
- `docs/logging-api.md`：`monobase.common.logging` 模块 API 接口文档，覆盖公开对象、配置参数、标准库日志拦截、兼容入口和使用边界。
- `docs/retry-api.md`：`monobase.common.retry` 模块 API 接口文档，覆盖公开对象、参数、返回值、异常语义、业务示例、适用边界以及当前不封装 `with`/装饰器 API 的原因。
- `src/monobase/llm/config.py`：配置模型和 `ModelType`。
- `src/monobase/llm/exceptions.py`：自定义异常层次。
- `src/monobase/llm/prompts.py`：prompt 模板和 prompt 工厂。
- `src/monobase/llm/clients.py`：基础 client、文本 client、embedding client 和 client 工厂。
- `docs/llm-api.md`：`monobase.llm` 模块 API 接口文档，覆盖公开对象、参数、返回值、异常、文本调用、embedding 调用、streaming、thinking 和 Qwen 示例。
- `prompts/common_prompt_zh.j2`：中文通用 prompt 格式模板，定义 `===SYSTEM===` 和 `===USER===`，其中 `===USER===` 固定包含 `输入`、`说明`、`输出格式`、`示例` 四块。
- `prompts/common_prompt_en.j2`：英文通用 prompt 格式模板，定义 `===SYSTEM===` 和 `===USER===`，其中 `===USER===` 固定包含 `Input`、`Instructions`、`Output Format`、`Example` 四块。
- `prompts/summary`、`prompts/extract_info`、`prompts/classify`：示例 prompt 目录，每个目录包含 `prompt.j2`、`input_schema.json` 和 `output_schema.json`。
- `examples/llm/qwen_text.py`：Qwen 文本模型调用示例。
- `examples/llm/qwen_embedding.py`：Qwen embedding 模型调用示例。
- `examples/llm/qwen_streaming.py`：Qwen streaming 调用示例。
- `examples/llm/qwen_thinking.py`：Qwen thinking 模式调用示例。
- `examples/common/check_retry.py`：业务式通用重试检查脚本，模拟外部库存服务临时失败后成功，分别演示 `run_with_retry()` 和 `get_retry()`。
- `examples/db/sql_repo_example.py`：关系型数据库 repo 使用示例，展示同步/异步 `SQLDatabaseConfig`、session factory、`session_scope` 和 `create_sql_repo()`。
- `examples/db/neo4j_repo_example.py`：Neo4j repo 使用示例，展示同步/异步 driver 创建、`create_neo4j_repo()`、`merge_node` 和 `create_relationship`。
- `examples/llm/check_prompt_templates.py`：可直接运行的业务式 prompt 模板检查脚本，加载模板、校验输入、渲染 prompt 并校验模拟输出。
- `tests/common/`：基础模块 pytest 自动化测试。
- `tests/db/`：数据库模块轻量测试，目前覆盖 schema 输入转换、同步/异步 repo factory、session scope 模式选择和 Neo4j identifier 校验。
- `tests/llm/`：LLM 模块 pytest 自动化测试。
- `README.md`：面向使用者的设计、用法、示例和测试说明。

## 环境配置和运行手册

推荐使用 `uv`：

```bash
uv sync --extra test
uv sync --extra db --extra test
uv run python examples/llm/check_prompt_templates.py
uv run pytest -q
```

LLM 模块 API 文档入口：

```text
docs/llm-api.md
```

编辑器使用的项目解释器为：

```text
/Users/llh/PycharmProjects/monobase/.venv/bin/python
```

IDE import 解析约定：

- Python 包采用 `src` layout，`monobase` 实际位于 `src/monobase`。
- PyCharm/IntelliJ 需要使用项目 `.venv` 解释器，并将 `src` 标记为 Sources Root；项目中已提供 `.idea/monobase.iml` 和 `.idea/modules.xml` 辅助识别。
- VS Code/Pylance 可读取根目录 `pyrightconfig.json`，其中 `extraPaths` 已包含 `src`。

备用的标准虚拟环境方式：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
```

如果在较旧的系统 Python/pip 环境中做本地验证，也可以直接安装依赖：

```bash
python3 -m pip install 'httpx>=0.27.0' 'jinja2>=3.1.0' 'jsonschema>=4.22.0' 'loguru>=0.7.0' 'python-dotenv>=1.0.0' 'tenacity>=8.2.0' 'pytest>=8.0.0'
```

数据库模块真实连库能力通过可选依赖启用：

```bash
uv sync --extra db --extra test
python -m pip install -e '.[db,test]'
```

Qwen 示例会通过 `python-dotenv` 自动加载项目根目录 `.env`。可从 `.env.example` 复制并填写 `QWEN_BASE_URL` 和 `QWEN_API_KEY`。模型名称不写入 `.env`，由每次具体业务调用传入。

## 测试和验证

运行：

```bash
uv run python examples/llm/check_prompt_templates.py
uv run pytest -q
```

当前验证结果：业务式 prompt 模板检查脚本运行成功；`uv run pytest -q` 最新结果为 `50 passed in 0.28s`；Python 编译检查成功。

## 当前决策和约定

- 模块目标运行环境为 Python 3.12+，仓库包含 `.python-version` 和 `uv.lock`。
- Python 包采用 `src` layout，打包发现目录为 `src`，pytest 的 `pythonpath` 指向 `src`。
- 后续通用模块建议使用 `src/monobase/<module_name>/` 结构，并在 `examples/<module_name>/` 和 `tests/<module_name>/` 下放对应示例与测试。
- 数据库模块放在 `src/monobase/db/`，关系型数据库共性使用 SQLAlchemy repo；同步和异步分别使用独立类，避免同一方法既可能返回 coroutine 又可能返回实体对象。调用方通过 `async_mode` 参数选择连接、session scope 和 repo。
- MySQL 和 PostgreSQL 的方言差异只在 upsert 子类中处理；Neo4j 使用独立 repo，不与 SQL ORM repo 强行合并。
- 数据库驱动依赖属于可选依赖组 `db`，包括 `sqlalchemy`、`asyncmy`、`asyncpg`、`pymysql`、`psycopg[binary]` 和 `neo4j`。未安装时导入 `monobase.db` 不应强制失败，只有创建真实 driver/engine 或执行 SQLAlchemy 操作时抛出 `DatabaseDependencyError`。
- Neo4j 的 label、relationship type 和 property key 不能通过 Cypher 参数绑定，模块使用严格 identifier 校验后加反引号引用；动态值继续通过参数传入。
- 通用重试机制当前放在 `src/monobase/common/retry.py`，以 `tenacity.Retrying` 作为底层执行器，对外暴露项目自己的轻量配置与 helper。重试决策保留在业务函数边界，底层 LLM client 默认不强行重试；业务可通过 `run_with_retry()` 包裹函数，或通过 `get_retry()` 获取原生 `Retrying`。
- 当前暂不新增独立的通用多线程模块。项目已有同步/异步双入口设计，LLM/DB 等 I/O 场景优先通过原生 async 能力、驱动连接池或业务层显式批处理解决；不要用线程池隐藏同步/异步边界。若后续多个业务模块重复需要有界并发、结果保序、失败收集、批量限流、取消/超时和线程池生命周期管理，再考虑在 `monobase.common` 下增加轻量并发 helper。
- `IDGenerator` 作为轻量工具类集中放置常见字符串 ID 生成入口；当前只封装 `uuid4` 和外部注入的 Snowflake 迭代器，不在公共层内置具体 Snowflake 算法、机器号或跨服务分配策略。
- 通用日志能力放在 `src/monobase/common/logging.py`，边界保持在日志系统启动配置、标准库日志拦截、Loguru sink 组织和配置对象；日志等级说明、生产告警策略和业务字段规范属于项目策略或业务文档，不固化成底层通用 API。
- `examples/` 下的脚本定位为业务使用示例或手动验证入口，代码应接近真实业务调用方式；`tests/` 下的脚本定位为 pytest 自动化回归测试，适合使用 mock、断言和异常分支覆盖。
- 示例脚本通过 `monobase.common.load_project_env` 加载项目根目录 `.env`，但真实密钥文件不应提交到仓库。
- HTTP 调用使用 `httpx.Client`；业务检查脚本通过本地 prompt 和模拟输出来检查模板契约，pytest 测试通过 `httpx.MockTransport` 模拟 API。
- Chat 和 embedding endpoint 采用 OpenAI-compatible 格式。`base_url` 可以是以 `/v1` 结尾的 API 根地址，也可以是以 `chat/completions` 或 `embeddings` 结尾的完整 endpoint。
- 只有在使用 `PromptTemplate` 时，文本输入变量才会先通过 `input_schema.json` 校验，文本输出才会按 JSON 解析并通过 `output_schema.json` 校验；直接传入原始 messages 时返回文本内容。
- `TextLLMClient.invoke()` 提供 `validate_input` 和 `validate_output` 两个参数，分别控制是否启用输入 schema 校验和输出 JSON/schema 校验；默认都为 `True`。
- Streaming 当前通过 `TextLLMClient.invoke(stream=True)` 或 `invoke_stream()` 启用，请求 payload 包含 `stream: true`，并逐行解析 `data:` SSE chunk 中的 `choices[0].delta.content` 或 `choices[0].text`；该路径逐段返回文本 delta，不聚合最终结果，也不对最终流式内容做 schema 校验。
- 具体 prompt 的 `prompt.j2` 使用与 `prompts/common_prompt_zh.j2` 一致的分段格式：`===SYSTEM===`、`===USER===`，且 `===USER===` 内按顺序包含 `输入:`、`说明:`、`输出格式:`、`示例:`。

## 已知问题和后续事项

- 未包含真实 Qwen 集成测试，因为 API 凭证依赖具体环境。
- 系统 Python 3.9 加旧版 pip 做 editable install 时可能遇到 site-packages 权限问题；推荐使用 `uv` 创建的项目虚拟环境。
- 通用重试模块目前只实现同步基础能力；后续可按需要补充指数退避、HTTP/LLM 预置异常策略，以及异步重试能力。
- 数据库模块当前没有真实 MySQL、PostgreSQL、Neo4j 集成测试；后续如引入 Docker Compose 或测试数据库，可补充真实连接、事务回滚和 upsert 行为验证。
