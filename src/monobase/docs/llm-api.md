# monobase.llm 模块 API 接口文档

本文档描述 `monobase.llm` 模块对外暴露的主要 API、参数、返回值、异常和典型调用方式。

`monobase.llm` 当前支持两类 OpenAI-compatible 大模型接口：

- 文本/对话模型：`chat/completions`
- 向量模型：`embeddings`

## 1. 公开对象总览

`monobase.llm` 对外导出以下核心对象：

| 类型 | 名称 | 说明 |
| --- | --- | --- |
| 配置 | `LLMConfig` | 文本和 embedding client 共用的运行时配置 |
| 枚举 | `ModelType` | 模型类别，支持 `text` 和 `embedding` |
| Prompt | `PromptTemplate` | 单个 Jinja2 prompt 模板及输入/输出 schema |
| Prompt | `PromptFactory` | 从文件目录加载 prompt 模板 |
| Client | `BaseLLMClient` | 文本和 embedding client 的抽象基类 |
| Client | `TextLLMClient` | 文本/对话模型 client |
| Client | `EmbeddingLLMClient` | embedding 模型 client |
| Factory | `LLMClientFactory` | 根据 `LLMConfig.model_type` 创建 client |
| 异常 | `LLMError` 等 | LLM 模块异常基类和具体异常 |

## 2. 配置接口

### 2.1 ModelType

```python
class ModelType(str, Enum):
    TEXT = "text"
    EMBEDDING = "embedding"
```

可传入枚举值，也可传入字符串：

```python
ModelType.TEXT
"text"
ModelType.EMBEDDING
"embedding"
```

### 2.2 LLMConfig

```python
LLMConfig(
    base_url: str,
    api_key: str,
    model: str,
    model_type: ModelType | str,
    stream: bool = False,
    thinking: bool = False,
    temperature: float | None = None,
    top_p: float | None = None,
    timeout: float = 30.0,
    max_tokens: int | None = None,
    extra_params: dict[str, Any] = {},
)
```

参数说明：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `base_url` | 是 | API 根地址或完整 endpoint。例如 `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| `api_key` | 是 | API Key，会以 `Authorization: Bearer <api_key>` 方式传入 |
| `model` | 是 | 模型名称，例如 `qwen-plus`、`qwen3-plus`、`text-embedding-v4` |
| `model_type` | 是 | 模型类别，支持 `text` 或 `embedding` |
| `stream` | 否 | 默认是否启用 streaming |
| `thinking` | 否 | 默认是否启用 thinking 模式 |
| `temperature` | 否 | 文本生成温度 |
| `top_p` | 否 | nucleus sampling 参数 |
| `timeout` | 否 | HTTP 请求超时时间，单位秒 |
| `max_tokens` | 否 | 最大输出 token 数 |
| `extra_params` | 否 | 透传到请求 payload 的扩展参数 |

配置校验：

- `base_url` 为空时抛出 `ConfigurationError`
- `api_key` 为空时抛出 `ConfigurationError`
- `model` 为空时抛出 `ConfigurationError`
- `model_type` 不支持时抛出 `ConfigurationError`

扩展参数示例：

```python
config = LLMConfig(
    base_url=os.environ["QWEN_BASE_URL"],
    api_key=os.environ["QWEN_API_KEY"],
    model="qwen-plus",
    model_type=ModelType.TEXT,
    temperature=0.2,
    max_tokens=1024,
    extra_params={"response_format": {"type": "json_object"}},
)
```

## 3. Prompt 模板接口

### 3.1 Prompt 目录约定

每个 prompt 模板使用一个独立目录：

```text
prompts/
  summary/
    prompt.j2
    input_schema.json
    output_schema.json
```

文件说明：

| 文件 | 说明 |
| --- | --- |
| `prompt.j2` | Jinja2 模板文件 |
| `input_schema.json` | 输入变量 JSON Schema |
| `output_schema.json` | 模型结构化输出 JSON Schema |

### 3.2 PromptTemplate

```python
PromptTemplate(
    name: str,
    template_text: str,
    schema: dict[str, Any],
    input_schema: dict[str, Any] = {"type": "object"},
)
```

通常不需要手动实例化，推荐通过 `PromptFactory.load()` 创建。

#### render

```python
render(
    variables: dict[str, Any],
    *,
    validate_input: bool = True,
) -> str
```

作用：

- 可选地使用 `input_schema.json` 校验 `variables`
- 使用 Jinja2 渲染 prompt
- Jinja2 使用 `StrictUndefined`，模板变量缺失会抛出异常

示例：

```python
template = prompt_factory.load("summary")
prompt = template.render({"user_input": "需要摘要的文本"})
```

异常：

- 输入不符合 schema：`SchemaValidationError`
- Jinja2 渲染失败：`PromptRenderError`

#### validate_input

```python
validate_input(variables: dict[str, Any]) -> None
```

使用 `input_schema.json` 校验输入变量。

#### validate

```python
validate(result: Any) -> None
```

使用 `output_schema.json` 校验模型解析后的结构化输出。

### 3.3 PromptFactory

```python
PromptFactory(prompt_dir: str | Path)
```

#### load

```python
load(name: str) -> PromptTemplate
```

根据 prompt 名称加载：

- `prompts/<name>/prompt.j2`
- `prompts/<name>/input_schema.json`
- `prompts/<name>/output_schema.json`

示例：

```python
from pathlib import Path

prompt_factory = PromptFactory(Path("prompts"))
summary_template = prompt_factory.load("summary")
```

异常：

- prompt 文件不存在：`PromptTemplateError`
- input schema 文件不存在：`PromptTemplateError`
- output schema 文件不存在：`PromptTemplateError`
- schema 不是合法 JSON：`SchemaValidationError`
- schema 不符合 JSON Schema 规范：`SchemaValidationError`

#### load_all

```python
load_all() -> dict[str, PromptTemplate]
```

加载 prompt 根目录下所有子目录。

## 4. Client 工厂接口

### 4.1 LLMClientFactory.create

```python
LLMClientFactory.create(
    config: LLMConfig,
    prompt_factory: PromptFactory | None = None,
    http_client: httpx.Client | None = None,
) -> BaseLLMClient
```

根据 `config.model_type` 自动创建 client：

| `model_type` | 返回类型 |
| --- | --- |
| `text` | `TextLLMClient` |
| `embedding` | `EmbeddingLLMClient` |

示例：

```python
config = LLMConfig(
    base_url=os.environ["QWEN_BASE_URL"],
    api_key=os.environ["QWEN_API_KEY"],
    model="qwen-plus",
    model_type=ModelType.TEXT,
)

client = LLMClientFactory.create(config, prompt_factory=PromptFactory("prompts"))
```

`http_client` 主要用于测试或复用外部 `httpx.Client`。

## 5. 文本模型接口

### 5.1 TextLLMClient.invoke

```python
invoke(
    prompt_template: str | PromptTemplate | None = None,
    variables: dict[str, Any] | None = None,
    messages: list[dict[str, str]] | None = None,
    stream: bool | None = None,
    thinking: bool | None = None,
    validate_input: bool = True,
    validate_output: bool = True,
) -> Any
```

调用模式：

| 模式 | 传参方式 | 返回值 |
| --- | --- | --- |
| 使用 prompt 名称 | `prompt_template="summary"` + `variables={...}` | 默认返回通过 schema 校验后的 `dict` / `list` 等结构化对象 |
| 使用 PromptTemplate 对象 | `prompt_template=template` + `variables={...}` | 默认返回结构化对象 |
| 直接传 messages | `messages=[{"role": "user", "content": "..."}]` | 返回模型原始文本 |
| 流式调用 | `stream=True` | 返回 `Generator[str, None, None]` |

参数说明：

| 参数 | 说明 |
| --- | --- |
| `prompt_template` | prompt 名称或 `PromptTemplate` 对象 |
| `variables` | prompt 渲染变量 |
| `messages` | OpenAI-compatible chat messages；传入后不使用 prompt 模板 |
| `stream` | 覆盖 `config.stream`，决定本次是否流式 |
| `thinking` | 覆盖 `config.thinking`，决定本次是否传入 `enable_thinking` |
| `validate_input` | 是否启用输入变量 schema 校验 |
| `validate_output` | 是否启用模型输出 JSON 解析和 output schema 校验 |

非流式 prompt 调用示例：

```python
result = client.invoke(
    prompt_template="summary",
    variables={"user_input": "通用大模型 API 模块需要兼顾可扩展性和可测试性。"},
    stream=False,
    thinking=False,
)

print(result["summary"])
print(result["keywords"])
```

直接 messages 调用示例：

```python
content = client.invoke(
    messages=[
        {"role": "system", "content": "你是一个严谨的助手。"},
        {"role": "user", "content": "请用一句话解释 JSON Schema。"},
    ],
    stream=False,
)

print(content)
```

关闭输出校验：

```python
raw_text = client.invoke(
    prompt_template="summary",
    variables={"user_input": "需要摘要的文本"},
    validate_output=False,
)
```

注意：当 `validate_output=False` 时，返回模型原始文本，不再解析 JSON。

### 5.2 TextLLMClient.invoke_stream

```python
invoke_stream(
    prompt_template: str | PromptTemplate | None = None,
    variables: dict[str, Any] | None = None,
    messages: list[dict[str, str]] | None = None,
    thinking: bool | None = None,
    validate_input: bool = True,
    validate_output: bool = True,
) -> Generator[str, None, None]
```

示例：

```python
for chunk in client.invoke_stream(
    prompt_template="summary",
    variables={"user_input": "请演示 streaming 输出。"},
    thinking=False,
):
    print(chunk, end="", flush=True)
```

也可以通过 `invoke(stream=True)` 获得相同效果：

```python
for chunk in client.invoke(
    prompt_template="summary",
    variables={"user_input": "请演示 streaming 输出。"},
    stream=True,
):
    print(chunk, end="", flush=True)
```

当前 streaming 行为：

- 返回每个 SSE chunk 中的文本 delta
- 不聚合最终完整文本
- 不对最终流式内容执行 output schema 校验
- streaming chunk 不是合法 JSON 时抛出 `StreamingError`

### 5.3 Thinking 模式

`thinking=True` 时，请求 payload 会包含：

```json
{
  "enable_thinking": true
}
```

`thinking=False` 时，请求 payload 会包含：

```json
{
  "enable_thinking": false
}
```

示例：

```python
result = client.invoke(
    prompt_template="summary",
    variables={"user_input": "比较 thinking 模式和普通模式。"},
    thinking=True,
)
```

## 6. Embedding 模型接口

### 6.1 EmbeddingLLMClient.invoke

```python
invoke(
    input_texts: str | Iterable[str],
    **kwargs: Any,
) -> list[float] | list[list[float]]
```

输入和返回值：

| 输入 | 返回值 |
| --- | --- |
| 单个字符串 | 单个向量 `list[float]` |
| 字符串列表或可迭代对象 | 向量列表 `list[list[float]]` |

示例：

```python
vector = embedding_client.invoke(input_texts="单条文本")
print(len(vector))
```

```python
vectors = embedding_client.invoke(input_texts=["文本1", "文本2"])
print(len(vectors))
print(len(vectors[0]))
```

返回向量会按 API 响应中的 `index` 字段排序。

## 7. BaseLLMClient 公共能力

### 7.1 close

```python
close() -> None
```

关闭内部创建的 `httpx.Client`。

### 7.2 上下文管理器

client 支持 `with` 语法：

```python
with LLMClientFactory.create(config, prompt_factory=prompts) as client:
    result = client.invoke(prompt_template="summary", variables={"user_input": "..."})
```

退出 `with` 块时会自动关闭由模块内部创建的 HTTP client。

### 7.3 endpoint 拼接规则

`base_url` 支持两种形式：

```text
https://dashscope.aliyuncs.com/compatible-mode/v1
https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions
```

当 `base_url` 已经以目标 suffix 结尾时直接使用；否则自动拼接：

- 文本模型：`<base_url>/chat/completions`
- embedding 模型：`<base_url>/embeddings`

## 8. 异常接口

异常继承关系：

```text
LLMError
  ConfigurationError
    UnsupportedModelTypeError
  PromptTemplateError
    PromptRenderError
  SchemaValidationError
  ModelResponseError
  APIRequestError
    StreamingError
```

异常说明：

| 异常 | 场景 |
| --- | --- |
| `LLMError` | LLM 模块所有异常的基类 |
| `ConfigurationError` | `base_url`、`api_key`、`model` 缺失或 `model_type` 非法 |
| `UnsupportedModelTypeError` | client 工厂无法识别模型类别 |
| `PromptTemplateError` | prompt 文件或 schema 文件不存在、读取失败 |
| `PromptRenderError` | Jinja2 模板渲染失败，例如变量缺失 |
| `SchemaValidationError` | JSON Schema 文件格式错误，或输入/输出不符合 schema |
| `ModelResponseError` | API 响应结构不符合预期，或模型输出不是合法 JSON |
| `APIRequestError` | API 超时、HTTP 错误、网络错误 |
| `StreamingError` | streaming 请求失败、中断或 chunk 格式错误 |

推荐业务捕获方式：

```python
from monobase.llm import LLMError

try:
    result = client.invoke(prompt_template="summary", variables={"user_input": "..."})
except LLMError as exc:
    logger.exception("LLM 调用失败: %s", exc)
    raise
```

## 9. 完整 Qwen 文本调用示例

```python
import os
from pathlib import Path

from monobase.common import load_project_env
from monobase.llm import LLMClientFactory, LLMConfig, ModelType, PromptFactory


def main() -> None:
    load_project_env(Path(__file__))

    config = LLMConfig(
        base_url=os.environ["QWEN_BASE_URL"],
        api_key=os.environ["QWEN_API_KEY"],
        model="qwen-plus",
        model_type=ModelType.TEXT,
        temperature=0.2,
        timeout=60,
    )

    prompts = PromptFactory(Path(__file__).resolve().parents[2] / "prompts")
    client = LLMClientFactory.create(config, prompt_factory=prompts)

    result = client.invoke(
        prompt_template="summary",
        variables={"user_input": "通用大模型 API 模块需要清晰的配置、模板和校验设计。"},
        stream=False,
        thinking=False,
        validate_input=True,
        validate_output=True,
    )

    print(result)


if __name__ == "__main__":
    main()
```

## 10. 完整 Qwen Embedding 调用示例

```python
import os
from pathlib import Path

from monobase.common import load_project_env
from monobase.llm import LLMClientFactory, LLMConfig, ModelType


def main() -> None:
    load_project_env(Path(__file__))

    config = LLMConfig(
        base_url=os.environ["QWEN_BASE_URL"],
        api_key=os.environ["QWEN_API_KEY"],
        model="text-embedding-v4",
        model_type=ModelType.EMBEDDING,
        timeout=60,
    )

    client = LLMClientFactory.create(config)
    vectors = client.invoke(input_texts=["文本1", "文本2"])

    print(f"vector_count={len(vectors)}")
    print(f"first_vector_dim={len(vectors[0])}")


if __name__ == "__main__":
    main()
```

## 11. 测试与示例脚本

业务式脚本：

```bash
uv run python examples/llm/check_prompt_templates.py
uv run python examples/llm/qwen_text.py
uv run python examples/llm/qwen_embedding.py
uv run python examples/llm/qwen_streaming.py
uv run python examples/llm/qwen_thinking.py
```

自动化测试：

```bash
uv run pytest -q
```
