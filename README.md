# 通用后端基础模块

这是一个可扩展、可测试的 Python 后端通用模块集合。当前包含大模型 API 调用、通用重试、日志初始化、字符串 ID 生成，以及 MySQL、PostgreSQL、Neo4j 数据库访问基础能力。

模块 API 接口文档：

- [LLM API 文档](/Users/llh/PycharmProjects/monobase/docs/llm-api.md)
- [Retry API 文档](/Users/llh/PycharmProjects/monobase/docs/retry-api.md)
- [Logging API 文档](/Users/llh/PycharmProjects/monobase/docs/logging-api.md)
- [DB API 文档](/Users/llh/PycharmProjects/monobase/docs/db-api.md)

## 推荐目录结构

```text
monobase/
  docs/
    db-api.md
    llm-api.md
    logging-api.md
    retry-api.md
  src/
    monobase/
      __init__.py
      common/
        __init__.py
        env.py
        ids.py
        logging.py
        retry.py
      db/
        __init__.py
        exceptions.py
        neo4j.py
        relational.py
        sql.py
      llm/
        __init__.py
        clients.py
        config.py
        exceptions.py
        prompts.py
  prompts/
    common_prompt_zh.j2
    common_prompt_en.j2
    summary/
      prompt.j2
      input_schema.json
      output_schema.json
    extract_info/
      prompt.j2
      input_schema.json
      output_schema.json
    classify/
      prompt.j2
      input_schema.json
      output_schema.json
  examples/
    common/
      check_retry.py
    db/
      neo4j_repo_example.py
      sql_repo_example.py
    llm/
      check_prompt_templates.py
      qwen_text.py
      qwen_embedding.py
      qwen_streaming.py
      qwen_thinking.py
  tests/
    common/
      test_ids.py
      test_env.py
      test_retry.py
    db/
      test_neo4j_helpers.py
      test_sql_helpers.py
    llm/
      test_clients.py
      test_prompt_templates.py
  pyproject.toml
  setup.cfg
```

## 核心类设计

- `LLMConfig`: 统一管理 `base_url`、`api_key`、`model`、`model_type`、`stream`、`thinking`、`temperature`、`top_p`、`timeout`、`max_tokens`、`extra_params`。
- `monobase.common.env`: 基础环境变量能力，提供 `.env` 文件加载和从当前路径向上查找项目 `.env` 的工具函数。
- `monobase.common.ids`: 字符串 ID 生成工具，提供 `IDGenerator.create_uuid4()` 和基于外部 Snowflake 迭代器的 `create_snowflake()`。
- `monobase.common.logging`: 通用日志初始化能力，基于 Loguru 提供 `LoggingConfig`、`configure_logging()` 和标准库 logging 拦截。
- `monobase.common.retry`: 通用同步重试能力，基于 `tenacity.Retrying` 提供 `RetryConfig`、`get_retry()`、`build_retrying()` 和 `run_with_retry()`。
- `monobase.db`: 通用数据库访问能力，关系型数据库基于 SQLAlchemy 提供同步/异步 repo、session 工具和 upsert，Neo4j 基于官方 driver 提供同步/异步节点、关系和 Cypher 运行工具。
- `PromptTemplate`: 表示一个提示词模板，提供 `render(variables)` 和 `validate(result)`；输入变量和结构化输出检查都使用 `jsonschema.Draft202012Validator`。
- `PromptFactory`: 从目录加载 `prompt.j2`、`input_schema.json` 和 `output_schema.json`，支持 `load(name)` 与 `load_all()`。
- `BaseLLMClient`: 文本与向量 client 的统一抽象。
- `TextLLMClient`: OpenAI-compatible chat completions 调用，支持非流式、流式、thinking 开关、模板渲染和结构化输出校验。
- `EmbeddingLLMClient`: OpenAI-compatible embeddings 调用，支持单文本或文本列表输入。
- `LLMClientFactory`: 根据 `config.model_type` 自动创建 `TextLLMClient` 或 `EmbeddingLLMClient`。

## 安装依赖

推荐使用 `uv` 管理项目环境，当前项目已 pin 到 Python 3.12：

```bash
uv sync --extra test
uv run python --version
uv run python examples/llm/check_prompt_templates.py
uv run pytest -q
```

使用数据库模块时额外安装可选依赖：

```bash
uv sync --extra db --extra test
```

编辑器解释器可选择：

```text
/Users/llh/PycharmProjects/monobase/.venv/bin/python
```

如果编辑器里 `from monobase...` 标红，请确认：

- PyCharm/IntelliJ：项目解释器选择上面的 `.venv/bin/python`，并将 `src` 标记为 Sources Root。项目中已提供 `.idea/monobase.iml` 和 `.idea/modules.xml` 辅助识别。
- VS Code/Pylance：项目根目录已有 `pyrightconfig.json`，其中 `extraPaths` 包含 `src`。

也可以使用标准虚拟环境：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
python -m pip install -e '.[db,test]'
```

在不使用 editable 安装时：

```bash
python3 -m pip install 'httpx>=0.27.0' 'jinja2>=3.1.0' 'jsonschema>=4.22.0' 'loguru>=0.7.0' 'python-dotenv>=1.0.0' 'tenacity>=8.2.0' 'pytest>=8.0.0'
```

## 环境变量

示例脚本会自动读取项目根目录的 `.env` 文件。先复制模板：

```bash
cp .env.example .env
```

然后填写：

```dotenv
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
QWEN_API_KEY=你的 DashScope API Key
```

模型名称不放在 `.env` 中，由具体业务调用传入，例如示例脚本中的 `model_name = "qwen-plus"`。

## 通用重试机制

通用重试模块位于 [src/monobase/common/retry.py](/Users/llh/PycharmProjects/monobase/src/monobase/common/retry.py)，适合在业务函数边界显式使用。底层使用 `tenacity.Retrying`，默认 `reraise=True`，最后一次仍失败时会把原异常抛给外层。

业务场景下可直接运行的重试检查脚本：

```bash
uv run python examples/common/check_retry.py
```

直接执行业务函数：

```python
from monobase.common import RetryConfig, run_with_retry


def call_remote_service():
    ...


result = run_with_retry(
    call_remote_service,
    exception=TimeoutError,
    config=RetryConfig(max_attempts=3, wait_seconds=1),
)
```

如果业务代码需要拿到原生 `Retrying`：

```python
from monobase.common import get_retry

retrying = get_retry(TimeoutError, max_attempts=3, wait_seconds=1)
result = retrying(call_remote_service)
```

重试策略应由业务层决定。对于 LLM 调用，建议只重试超时、连接错误、429 或 5xx 这类临时失败；不要重试输入校验失败、输出 schema 校验失败、鉴权失败或已经开始消费的 streaming 响应。

## 通用日志初始化

日志模块位于 [src/monobase/common/logging.py](/Users/llh/PycharmProjects/monobase/src/monobase/common/logging.py)，用于在应用启动时统一配置 Loguru，并拦截标准库 logging、Uvicorn 和 FastAPI 日志。

```python
from pathlib import Path

from monobase.common import LoggingConfig, configure_logging

configure_logging(
    LoggingConfig(
        level="INFO",
        env="dev",
        log_to_file=True,
        file_path=Path("logs/app.log"),
    )
)
```

日志模块只负责基础设施初始化；具体业务日志字段、告警规则和不同服务的保留策略仍建议放在业务配置或项目文档中。

## 通用数据库访问

数据库模块位于 [src/monobase/db](/Users/llh/PycharmProjects/monobase/src/monobase/db)，API 文档位于 [docs/db-api.md](/Users/llh/PycharmProjects/monobase/docs/db-api.md)。数据库驱动属于可选依赖，业务使用前安装 `.[db]`。

关系型数据库使用 SQLAlchemy，MySQL 和 PostgreSQL 共享基础 CRUD，并通过 `async_mode` 决定同步或异步：

```python
from monobase.db import SQLDatabaseConfig, create_session_factory_from_config, create_sql_repo, session_scope

config = SQLDatabaseConfig(
    url="mysql+asyncmy://user:password@127.0.0.1:3306/app",
    async_mode=True,
)
session_factory = create_session_factory_from_config(config)
repo = create_sql_repo(User, dialect="mysql", async_mode=config.async_mode)

async with session_scope(session_factory, async_mode=config.async_mode) as session:
    user = await repo.create(session, {"name": "Alice", "email": "alice@example.com"})
    await repo.upsert(session, {"id": user.id, "name": "Alice"})
```

同步模式把 `async_mode=False`，并使用同步 driver URL，例如 `mysql+pymysql://...` 或 `postgresql+psycopg://...`。

Neo4j 同样通过 `async_mode` 决定同步或异步：

```python
from monobase.db import Neo4jConfig, create_neo4j_driver, create_neo4j_repo

config = Neo4jConfig("neo4j://127.0.0.1:7687", ("neo4j", "password"), async_mode=True)
driver = create_neo4j_driver(config)
repo = create_neo4j_repo(driver, async_mode=config.async_mode)
user = await repo.merge_node("User", {"id": "u_001"}, {"name": "Alice"})
```

## 字符串 ID 生成

字符串 ID 工具类位于 [src/monobase/common/ids.py](/Users/llh/PycharmProjects/monobase/src/monobase/common/ids.py)，用于集中放置常见 ID 字符串生成入口。

```python
from monobase.common import IDGenerator

id_generator = IDGenerator()
request_id = id_generator.create_uuid4()
```

如果业务已有 Snowflake 生成器，可在初始化时注入：

```python
from monobase.common import IDGenerator

snowflake_generator = iter([10001, 10002])
id_generator = IDGenerator(snowflake_generator)

order_id = id_generator.create_snowflake()
```

## 示例 prompt.j2

中文通用格式模板：[prompts/common_prompt_zh.j2](/Users/llh/PycharmProjects/monobase/prompts/common_prompt_zh.j2)

```jinja2
===SYSTEM===
{{ system_instruction }}
===USER===
输入:
{% for field in input_fields -%}
    {{ field.label }}: {{ field.value }}
{% endfor %}

说明: {{ task_instruction }}

输出格式:
{% for item in output_dimensions %}
    {{ item.name }}: {{ item.description }}
{% endfor %}

示例:
{{ example_output }}
```

英文通用格式模板：[prompts/common_prompt_en.j2](/Users/llh/PycharmProjects/monobase/prompts/common_prompt_en.j2)

```jinja2
===SYSTEM===
{{ system_instruction }}
===USER===
Input:
{% for field in input_fields -%}
    {{ field.label }}: {{ field.value }}
{% endfor %}

Instructions: {{ task_instruction }}

Output Format:
{% for item in output_dimensions %}
    {{ item.name }}: {{ item.description }}
{% endfor %}

Example:
{{ example_output }}
```

文件：[prompts/summary/prompt.j2](/Users/llh/PycharmProjects/monobase/prompts/summary/prompt.j2)

```jinja2
===SYSTEM===
你是文本内容摘要专家，你的任务是客观提炼用户输入内容的核心信息。
===USER===
输入:
    待摘要内容: {{ user_input }}

说明: 请针对输入内容生成摘要和关键词，并严格有且仅有以JSON格式返回结果(不包括任何其他文本)。

输出格式:
    summary: 不超过120字的摘要，概括输入内容的核心意思
    keywords: 3到5个关键词数组，用于表示输入内容的关键主题

示例:
{
    "summary": "通用大模型 API 模块需要兼顾可扩展性、可测试性和清晰错误处理。",
    "keywords": ["大模型", "API", "可扩展性"]
}
```

## 示例 input_schema.json

文件：[prompts/summary/input_schema.json](/Users/llh/PycharmProjects/monobase/prompts/summary/input_schema.json)

```json
{
  "type": "object",
  "additionalProperties": false,
  "required": ["user_input"],
  "properties": {
    "user_input": {
      "type": "string",
      "minLength": 1
    }
  }
}
```

## 示例 output_schema.json

文件：[prompts/summary/output_schema.json](/Users/llh/PycharmProjects/monobase/prompts/summary/output_schema.json)

```json
{
  "type": "object",
  "additionalProperties": false,
  "required": ["summary", "keywords"],
  "properties": {
    "summary": {"type": "string", "minLength": 1},
    "keywords": {
      "type": "array",
      "minItems": 3,
      "maxItems": 5,
      "items": {"type": "string"}
    }
  }
}
```

## Qwen 文本模型调用示例

文件：[examples/llm/qwen_text.py](/Users/llh/PycharmProjects/monobase/examples/llm/qwen_text.py)

```bash
uv run python examples/llm/qwen_text.py
```

核心调用：

```python
result = client.invoke(
    prompt_template="summary",
    variables={"user_input": "..."},
    stream=False,
    thinking=False,
    validate_input=True,
    validate_output=True,
)
```

## Qwen Embedding 模型调用示例

文件：[examples/llm/qwen_embedding.py](/Users/llh/PycharmProjects/monobase/examples/llm/qwen_embedding.py)

```bash
uv run python examples/llm/qwen_embedding.py
```

核心调用：

```python
vectors = client.invoke(input_texts=["文本1", "文本2"])
```

## Streaming 调用示例

文件：[examples/llm/qwen_streaming.py](/Users/llh/PycharmProjects/monobase/examples/llm/qwen_streaming.py)

```python
for chunk in client.invoke(
    prompt_template="summary",
    variables={"user_input": "请演示 streaming 输出。"},
    stream=True,
    thinking=False,
):
    print(chunk, end="", flush=True)
```

## Thinking 模式调用示例

文件：[examples/llm/qwen_thinking.py](/Users/llh/PycharmProjects/monobase/examples/llm/qwen_thinking.py)

```python
thinking_off.invoke(prompt_template="summary", variables=variables, thinking=False)
thinking_on.invoke(prompt_template="summary", variables=variables, thinking=True)
```

`TextLLMClient` 会在请求 payload 中写入 `enable_thinking`，适配支持该参数的 Qwen/OpenAI-compatible 服务。

## 输出检查

当文本调用传入 `PromptTemplate` 或模板名称时，客户端默认会先使用 `input_schema.json` 校验传入的 `variables`，校验通过后才渲染 prompt 和请求模型。模型返回内容会被解析为 JSON，再调用 `output_schema.json` 对应的预编译 `jsonschema.Draft202012Validator` 校验输出结构。schema 支持 Draft 2020-12，并启用 `FormatChecker`，因此可检查 `date`、`email`、`uri` 等标准 format。

可以通过调用参数分别控制输入和输出检查：

```python
result = client.invoke(
    prompt_template="summary",
    variables={"user_input": "..."},
    validate_input=False,
    validate_output=False,
)
```

其中 `validate_input=False` 会跳过 `variables` 的输入 schema 检查；`validate_output=False` 会跳过模型输出 JSON 解析和 output schema 检查，并直接返回模型原始文本。

## 异常设计

- `ConfigurationError`: API Key、API URL、模型名称、模型类型等配置错误。
- `UnsupportedModelTypeError`: 工厂无法识别模型类别。
- `PromptTemplateError`: 模板文件缺失或读取失败。
- `PromptRenderError`: Jinja2 渲染失败，例如变量缺失。
- `SchemaValidationError`: input schema、output schema 格式错误，或输入变量/模型输出不符合 schema。
- `ModelResponseError`: 模型返回结构异常或输出不是合法 JSON。
- `APIRequestError`: API 请求超时、HTTP 错误或网络错误。
- `StreamingError`: streaming 响应中断或 chunk 格式错误。

## 测试与业务检查

业务场景下可直接运行的 prompt 模板检查脚本：

```bash
uv run python examples/llm/check_prompt_templates.py
```

该脚本不会真实调用 Qwen，只会加载本地 prompt 模板，校验输入 schema，渲染 prompt，并用模拟输出校验 output schema。

自动化测试放在 `tests/`，用于项目维护和回归验证：

```bash
uv run pytest -q
```
