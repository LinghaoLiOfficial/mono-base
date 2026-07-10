## 2026-06-21 15:03 CST - 通用大模型 API 调用模块

- 请求：设计并实现一个支持文本模型和 embedding 模型、prompt 模板目录、JSON Schema 校验、Qwen 示例和单元测试的通用大模型 API 调用模块。
- 操作：新增 `llm_api/` 核心包、`prompts/` 示例模板、`examples/` Qwen 调用示例、`tests/` 单元测试、项目依赖配置和 README 文档。
- 结果：模块支持 `LLMConfig` 配置、`PromptFactory` 加载模板、`TextLLMClient` 文本/流式/thinking 调用、`EmbeddingLLMClient` 向量调用、`LLMClientFactory` 自动创建 client，以及清晰的异常层次。
- 验证：运行 `python3 -m pytest -q`，结果为 `14 passed in 0.11s`。
- 后续事项：在真实 Qwen 环境中需要配置 `QWEN_BASE_URL`、`QWEN_API_KEY` 和模型名后再做集成测试。

## 2026-06-21 15:07 CST - 使用 uv 管理 Python 3.12 项目环境

- 请求：使用 `uv` 管理当前项目环境，并创建 Python 3.12 的项目编辑器解释器。
- 操作：运行 `uv venv --python 3.12` 创建 `.venv`，运行 `uv python pin 3.12` 写入 `.python-version`，将项目 Python 要求更新到 `>=3.12`，运行 `uv sync --extra test` 生成 `uv.lock` 并安装依赖。
- 结果：项目解释器为 `/Users/llh/PycharmProjects/monobase/.venv/bin/python`，实际版本为 Python 3.12.13。
- 验证：运行 `.venv/bin/python -m pytest -q`，结果为 `14 passed in 0.83s`。

## 2026-06-21 15:11 CST - 项目记忆文档中文化

- 请求：将 `codex-execution-log.md` 和 `codex-project-tech-doc.md` 都改为中文。
- 操作：把执行日志字段名和项目技术文档的标题、说明、架构、运行手册、测试说明、约定和已知问题统一改写为中文。
- 结果：两个项目记忆文件现在均使用中文描述，保留原有技术事实与命令。
- 验证：未运行测试；本次仅修改 Markdown 文档。

## 2026-06-21 15:14 CST - 明确使用 jsonschema 校验模型输出

- 请求：将大模型调用输出检查改为使用 `jsonschema`。
- 操作：调整 `PromptTemplate`，在初始化时使用 `Draft202012Validator` 预检查并编译 schema validator，输出校验统一调用该 validator，并启用 `FormatChecker`；新增 format 校验测试并更新 README。
- 结果：结构化文本输出校验明确由 `jsonschema` 执行，schema 格式错误和输出不符合 schema 都抛出 `SchemaValidationError`。
- 验证：运行 `uv run pytest -q`，结果为 `15 passed in 0.12s`。

## 2026-06-21 15:17 CST - 添加 dotenv 环境变量支持

- 请求：添加 `.env.example` 和 `python-dotenv` 支持，方便填写大模型 API URL、API Key 和模型名。
- 操作：新增 `.env.example` 和 `examples/env.py`，示例脚本启动时自动加载项目根目录 `.env`；将 `python-dotenv` 加入 `pyproject.toml`、`setup.cfg` 并运行 `uv sync --extra test` 更新 `uv.lock`。
- 结果：Qwen 示例可通过 `.env` 填写 `QWEN_BASE_URL`、`QWEN_API_KEY`、`QWEN_TEXT_MODEL`、`QWEN_THINKING_MODEL` 和 `QWEN_EMBEDDING_MODEL`。
- 验证：运行 `uv sync --extra test` 成功；运行 `uv run python -m py_compile llm_api/*.py examples/*.py tests/*.py` 成功；运行 `uv run pytest -q`，结果为 `15 passed in 0.11s`。

## 2026-06-21 15:24 CST - 重构为可扩展 src/monobase 模块结构

- 请求：为后续开发多个通用功能模块重构当前目录结构。
- 操作：将 `llm_api/` 迁移为 `src/monobase/llm/`，新增 `src/monobase/__init__.py`；将示例迁移到 `examples/llm/`，测试迁移到 `tests/llm/`；更新 import、打包配置、pytest pythonpath、README 和项目技术文档。
- 结果：LLM 模块现在通过 `monobase.llm` 导入，后续模块可按 `src/monobase/<module>/` 继续扩展。
- 验证：运行 `uv sync --extra test` 成功；运行 `uv run python -m py_compile src/monobase/**/*.py examples/llm/*.py tests/llm/*.py` 成功；运行 `uv run python -c 'from monobase.llm import LLMConfig, LLMClientFactory, PromptFactory; ...'` 成功；运行 `uv run pytest -q`，结果为 `15 passed in 0.10s`。

## 2026-06-21 15:29 CST - 将环境变量加载迁移到基础模块

- 请求：读取环境变量能力需要和 LLM 模块分开，放到基础模块中。
- 操作：新增 `src/monobase/common/env.py` 和 `src/monobase/common/__init__.py`，将 `.env` 加载能力封装为 `load_env_file` 和 `load_project_env`；删除 `examples/llm/env.py`，Qwen 示例改为从 `monobase.common` 导入；新增 `tests/common/test_env.py`。
- 结果：环境变量加载成为通用基础能力，LLM 示例只依赖 `monobase.common`，后续模块可复用同一套 `.env` 加载逻辑。
- 验证：运行 `uv sync --extra test` 成功；运行 `uv run python -m py_compile src/monobase/**/*.py examples/llm/*.py tests/**/*.py` 成功；运行 `uv run python -c 'from monobase.common import load_env_file, load_project_env; ...'` 成功；运行 `uv run pytest -q`，结果为 `18 passed in 0.10s`。

## 2026-06-21 15:34 CST - 统一 prompt.j2 分段格式

- 请求：根据给定提示词模板示例创建通用 Jinja2 prompt 模板，并将当前具体 prompt 改为相同格式。
- 操作：新增 `prompts/common_prompt.j2`，将 `summary`、`extract_info`、`classify` 的 `prompt.j2` 改为 `===SYSTEM===`、`===USER===`、`说明:`、`示例输出:` 的统一结构；新增内置 prompt 格式测试并更新 README 和技术文档。
- 结果：所有现有具体 prompt 均采用统一分段格式，后续新增 prompt 可参考 `common_prompt.j2`。
- 验证：运行 `uv run python -m py_compile src/monobase/**/*.py examples/llm/*.py tests/**/*.py` 成功；运行 `uv run pytest -q`，结果为 `19 passed in 0.12s`。

## 2026-06-21 15:38 CST - 规范 USER 段四块结构

- 请求：所有提示词模板的 `===USER===` 都应包含 `输入`、`说明`、`输出格式`、`示例`。
- 操作：更新 `prompts/common_prompt.j2` 以及 `summary`、`extract_info`、`classify` 的具体 `prompt.j2`，将 USER 段统一为 `输入:`、`说明:`、`输出格式:`、`示例:`；更新格式测试、README 和技术文档。
- 结果：现有所有 prompt 均符合 USER 段四块结构。
- 验证：运行 `uv run python -m py_compile src/monobase/**/*.py examples/llm/*.py tests/**/*.py` 成功；运行 `uv run pytest -q`，结果为 `19 passed in 0.12s`。

## 2026-06-21 16:12 CST - 添加英文通用 prompt 模板并删除 prompt factory 测试

- 请求：删除 `tests/llm/test_prompt_factory.py`，并为当前通用提示词模板增加英文版。
- 操作：删除 `tests/llm/test_prompt_factory.py`；新增 `prompts/common_prompt_en.j2`，与中文 `prompts/common_prompt_zh.j2` 保持相同结构；更新 README 和项目技术文档中的模板文件说明。
- 结果：通用 prompt 模板现在同时提供中文和英文版本，LLM 测试仅保留 client 相关测试。
- 验证：运行 `uv run python -m py_compile src/monobase/**/*.py examples/llm/*.py tests/**/*.py` 成功；运行 `uv run pytest -q`，结果为 `11 passed in 0.13s`。

## 2026-06-21 16:19 CST - 为 prompt 增加输入 JSON Schema 校验

- 请求：每个提示词对应的大模型 API 调用除输出结果格式检查外，也需要增加输入数据格式检查的 JSON 文件。
- 操作：为 `summary`、`extract_info`、`classify` prompt 目录新增 `input_schema.json`；扩展 `PromptTemplate` 支持输入 schema，并在 `render()` 前通过 `jsonschema` 校验 variables；更新 README 和项目技术文档；新增输入校验测试。
- 结果：使用 prompt 模板调用文本模型时，会先检查输入变量格式，再渲染 prompt、调用模型并检查输出结构。
- 验证：运行 `uv run pytest -q`，结果为 `12 passed in 0.10s`；运行 `uv run python -m py_compile src/monobase/**/*.py examples/llm/*.py tests/**/*.py` 成功；运行内置 prompt 加载检查，确认 `summary`、`extract_info`、`classify` 的输入和输出 schema 均可读取。

## 2026-06-21 16:23 CST - 统一输出 schema 文件名

- 请求：将每个提示词的输出格式 JSON 文件名统一为 `output_schema.json`。
- 操作：将 `summary`、`extract_info`、`classify` 目录中的 `schema.json` 改名为 `output_schema.json`；更新 `PromptFactory` 读取路径和错误信息；同步 README 和项目技术文档。
- 结果：每个 prompt 目录现在统一包含 `prompt.j2`、`input_schema.json` 和 `output_schema.json`。
- 验证：运行 `uv run python -m py_compile src/monobase/**/*.py examples/llm/*.py tests/**/*.py` 成功；运行 `uv run pytest -q`，结果为 `12 passed in 0.10s`；运行内置 prompt 加载检查，确认 `summary`、`extract_info`、`classify` 的 `output_schema.json` 均可读取。

## 2026-06-21 16:28 CST - 增加输入和输出校验开关

- 请求：传入参数需要有两个变量分别控制是否启用输入格式检查和输出格式检查。
- 操作：为 `TextLLMClient.invoke()` 和 `invoke_stream()` 增加 `validate_input`、`validate_output` 参数；`PromptTemplate.render()` 支持跳过输入 schema 校验；非流式调用在 `validate_output=False` 时直接返回模型原始文本；新增对应单元测试并更新 README 和项目技术文档。
- 结果：调用方可独立控制 prompt 输入变量校验和模型输出 JSON/schema 校验，默认均启用。
- 验证：运行 `uv run pytest -q`，结果为 `14 passed in 0.14s`；运行 `uv run python -m py_compile src/monobase/**/*.py examples/llm/*.py tests/**/*.py` 成功。

## 2026-06-21 16:33 CST - 新增业务式完整 LLM 模板检查脚本

- 请求：不要使用 pytest 专业测试文件，只需要真实业务中使用的测试 py 文件实例。
- 操作：删除 `tests/llm/test_prompt_template_contracts.py`；新增 `examples/llm/test_prompt_templates.py`，以普通脚本方式针对 `summary`、`extract_info`、`classify` 加载模板、校验输入、渲染 prompt 并校验模拟输出；更新 README 和项目技术文档。
- 结果：可通过 `uv run python examples/llm/test_prompt_templates.py` 在业务场景中直接检查完整 LLM 模板。
- 验证：运行 `uv run python examples/llm/test_prompt_templates.py` 成功；运行 `find src examples -name '*.py' -print0 | xargs -0 uv run python -m py_compile` 成功；移除 pytest 测试依赖和 pytest 配置以匹配业务脚本验证方式。

## 2026-06-21 16:42 CST - 明确 examples 与 tests 职责并恢复自动化测试

- 请求：判断 `examples` 的作用，确认业务检查脚本是否应放在 `examples`，并将原 pytest 测试放回 `tests`。
- 操作：将业务脚本改名为 `examples/llm/check_prompt_templates.py`；恢复 `tests/common/test_env.py`、`tests/llm/test_clients.py`、`tests/llm/test_prompt_templates.py`；恢复 `pytest` test extra 和 pytest 配置；更新 README 和项目技术文档。
- 结果：`examples` 用于手动业务示例，`tests` 用于自动化回归测试，二者职责分离。
- 验证：运行 `uv sync --extra test` 成功；运行 `uv run python examples/llm/check_prompt_templates.py` 成功；运行 `uv run pytest -q`，结果为 `26 passed in 0.11s`；运行 `find src examples tests -name '*.py' -print0 | xargs -0 uv run python -m py_compile` 成功。

## 2026-06-21 16:48 CST - 修复 IDE 中 monobase unresolved reference

- 请求：当前项目所有 Python 脚本中 `monobase` import 在编辑器里标红。
- 操作：验证 `uv run python` 和 `.venv/bin/python` 均可正常 import `monobase`；新增 `.idea/modules.xml`、`.idea/monobase.iml` 将 `src` 标记为 source root；新增 `pyrightconfig.json`，配置 `extraPaths: ["src"]`；更新 README 和项目技术文档说明 IDE 配置。
- 结果：运行环境导入正常，PyCharm/IntelliJ 与 VS Code/Pylance 都有对应的 `src` layout 解析配置。
- 验证：运行 `uv run python -c 'import monobase, monobase.llm, monobase.common; ...'` 成功；运行 `.venv/bin/python -c 'import monobase; ...'` 成功。

## 2026-06-21 16:52 CST - 从 dotenv 示例中移除模型名配置

- 请求：`.env.example` 不应包含具体模型定义，模型名应由每次业务调用传入。
- 操作：从 `.env.example` 删除 `QWEN_TEXT_MODEL`、`QWEN_THINKING_MODEL`、`QWEN_EMBEDDING_MODEL`；将 Qwen 示例脚本改为局部 `model_name` 业务参数；更新 README 和项目技术文档。
- 结果：`.env.example` 只保留 `QWEN_BASE_URL` 和 `QWEN_API_KEY`，模型选择回到具体业务调用代码中。
- 验证：运行 `uv run python examples/llm/check_prompt_templates.py` 成功；运行 `uv run pytest -q`，结果为 `26 passed in 0.11s`；运行 `find src examples tests -name '*.py' -print0 | xargs -0 uv run python -m py_compile` 成功。

## 2026-06-21 18:03 CST - 梳理 examples/llm 业务脚本

- Request: 用户要求介绍 `examples/llm` 中的所有业务脚本。
- Actions: 查看 `examples/llm/check_prompt_templates.py`、`qwen_text.py`、`qwen_embedding.py`、`qwen_streaming.py` 和 `qwen_thinking.py` 的源码，确认每个脚本的职责、运行依赖和调用方式。
- Result: 明确 `examples/llm` 当前包含一个本地 prompt 契约检查脚本和四个 Qwen 真实业务调用示例。
- Verification: 未运行测试；本次仅阅读和说明脚本用途。

## 2026-06-21 18:37 CST - 撰写 LLM 模块 API 接口文档

- Request: 用户要求为 `llm` 模块撰写模块 API 接口 Markdown 文档。
- Actions: 阅读 `src/monobase/llm/config.py`、`prompts.py`、`clients.py`、`exceptions.py` 和导出入口；新增 `docs/llm-api.md`，并在 `README.md` 添加文档入口链接。
- Result: 文档覆盖 `LLMConfig`、`ModelType`、`PromptTemplate`、`PromptFactory`、`LLMClientFactory`、文本调用、embedding 调用、streaming、thinking、异常和完整 Qwen 示例。
- Verification: 运行 `uv run python examples/llm/check_prompt_templates.py` 成功；运行 `uv run pytest -q`，结果为 `26 passed in 0.11s`；运行 `find src examples tests -name '*.py' -print0 | xargs -0 uv run python -m py_compile` 成功。

## 2026-06-21 18:53 CST - 精简 LLM API 文档结构

- Request: 用户认为 `docs/llm-api.md` 不需要 `快速开始` 章节。
- Actions: 删除 `快速开始` 章节及其中的安装、`.env` 和推荐导入说明，并重新编号后续 API 章节。
- Result: `docs/llm-api.md` 现在直接从公开对象总览开始，更符合纯 API 接口文档定位。
- Verification: 使用 `rg` 检查 Markdown 标题编号和旧章节文本，确认 `快速开始`、`1.1`、`1.2` 等旧内容已移除。

## 2026-06-21 20:56 CST - 实现通用同步重试模块

- Request: 事先设计并实现通用重试机制模块，方便后续业务函数中开箱使用 `tenacity.Retrying`。
- Actions: 新增 `src/monobase/common/retry.py`，实现 `RetryConfig`、`get_retry()`、`build_retrying()` 和 `run_with_retry()`；在 `monobase.common` 中导出重试能力；新增 `tests/common/test_retry.py`；将 `tenacity` 加入 `pyproject.toml` 和 `setup.cfg`，运行 `uv sync --extra test` 更新 `uv.lock`；更新 README 和项目技术文档。
- Result: 业务层可显式获取原生 `Retrying` 或直接用 `run_with_retry()` 包裹函数调用，默认最后一次失败时重新抛出原异常。
- Verification: 运行 `uv run pytest -q`，结果为 `30 passed in 0.16s`；运行 `find src examples tests -name '*.py' -print0 | xargs -0 uv run python -m py_compile` 成功。
- Follow-ups: 可按后续业务需要增加日志 hook、指数退避、HTTP/LLM 预置异常策略和异步重试能力。

## 2026-06-21 21:37 CST - 新增 Retry 业务示例脚本

- Request: 在 `examples` 中新建一个业务实例 Python 脚本来测试 Retry。
- Actions: 新增 `examples/common/check_retry.py`，模拟外部库存服务临时失败后成功，分别演示 `run_with_retry()` 和 `get_retry()`；更新 README 目录树、运行命令和项目技术文档。
- Result: 示例脚本可直接运行，展示业务函数边界如何显式启用通用重试机制。
- Verification: 运行 `uv run python examples/common/check_retry.py` 成功；运行 `uv run pytest -q`，结果为 `30 passed in 0.13s`；运行 `find src examples tests -name '*.py' -print0 | xargs -0 uv run python -m py_compile` 成功。

## 2026-06-21 21:45 CST - 说明 Retry 使用方式

- Request: 询问当前项目的 retry 如何使用，以及是否通过 `with` 或 `@` 注解实现。
- Actions: 基于当前 `monobase.common.retry` API 说明函数式调用、原生 `Retrying` 调用，以及未来可扩展的 decorator/context-manager 方向。
- Result: 明确当前项目推荐业务函数边界使用 `run_with_retry()` 或 `get_retry()`，暂未封装项目级 `with` 或装饰器 API。
- Verification: 未运行测试；本次仅说明现有使用方式。

## 2026-06-21 23:07 CST - 撰写 Retry 模块 API 接口文档

- Request: 为 retry 模块撰写模块 API 接口 Markdown 文档。
- Actions: 新增 `docs/retry-api.md`，覆盖 `RetryConfig`、`get_retry()`、`build_retrying()`、`run_with_retry()`、异常语义、业务示例、使用边界和 `with`/装饰器说明；在 README 添加 Retry API 文档入口；更新项目技术文档。
- Result: `monobase.common.retry` 现在拥有独立 API 文档，文档风格与现有 LLM API 文档保持一致。
- Verification: 运行 `uv run python examples/common/check_retry.py` 成功；运行 `uv run pytest -q`，结果为 `30 passed in 0.14s`；运行 `find src examples tests -name '*.py' -print0 | xargs -0 uv run python -m py_compile` 成功；使用 `rg` 检查 README、Retry API 文档和技术文档中的关键入口。

## 2026-06-23 14:25 CST - 评估字符串 ID 生成能力是否应抽象

- Request: 用户询问 `create_uuid4()`、`create_snowflake()` 这类字符串生成函数是否有必要封装成类似 retry 的通用模块。
- Actions: 基于现有 `monobase.common.retry` 的抽象边界和通用模块约定进行设计判断，并更新项目技术文档中的当前决策。
- Result: 建议暂不抽象成 retry 同级通用模块；只有当 ID 生成出现统一格式、前缀、可测试注入、跨服务 snowflake 配置或审计规范等真实策略需求时，再建立 `id_generator`/`identifier` 类模块。
- Verification: 未运行测试；本次仅进行架构判断和文档记录。

## 2026-06-23 14:46 CST - 新增字符串 ID 生成工具类

- Request: 用户要求生成一个工具类，将 `create_uuid4()` 和 `create_snowflake()` 相关能力放入其中。
- Actions: 新增 `src/monobase/common/ids.py`，实现 `IDGenerator`；在 `monobase.common` 中导出该类；新增 `tests/common/test_ids.py`；更新 README 和项目技术文档中的使用说明与模块约定。
- Result: 业务代码可通过 `IDGenerator.create_uuid4()` 生成 UUID4 字符串，也可注入外部 Snowflake 迭代器后通过 `create_snowflake()` 生成字符串 ID。
- Verification: 运行 `uv run pytest -q`，结果为 `33 passed in 0.17s`；运行 `find src examples tests -name '*.py' -print0 | xargs -0 uv run python -m py_compile` 成功。

## 2026-06-23 15:24 CST - 将字符串 ID 工具类重命名为 IDGenerator

- Request: 用户希望将 `StringIDGenerator` 改名为更短的 `IDGenerator`。
- Actions: 重命名 `src/monobase/common/ids.py` 中的类，并同步更新 `monobase.common` 导出、测试、README 和项目技术文档中的所有引用。
- Result: 现在统一通过 `IDGenerator` 访问字符串 ID 生成能力，类名更短且对外命名更简洁。
- Verification: 运行 `uv run pytest -q`，结果为 `33 passed in 0.13s`；运行 `find src examples tests -name '*.py' -print0 | xargs -0 uv run python -m py_compile` 成功；使用 `rg` 确认仓库中已无 `StringIDGenerator` 残留引用。

## 2026-06-23 16:10 CST - 评估日志配置是否应抽象为通用模块

- Request: 用户询问给定的 Loguru/标准 logging 拦截和启动配置是否有必要封装成类似 retry 的通用模块。
- Actions: 基于当前 `monobase.common.retry` 的抽象边界、项目已有通用模块约定，以及日志配置中的基础设施与项目策略混合程度进行架构判断。
- Result: 建议可以封装，但边界应比 retry 更克制：优先抽出 `configure_logging()`、`InterceptHandler` 和配置对象作为基础设施，不把大量日志等级说明、具体保留周期、ELK JSON 策略和业务日志内容固化进底层模块。
- Verification: 未运行测试；本次仅进行架构判断和文档记录。

## 2026-06-23 16:34 CST - 实现通用日志初始化模块

- Request: 用户要求实现前面评估过的通用日志模块。
- Actions: 新增 `src/monobase/common/logging.py`，实现 `LoggingConfig`、`InterceptHandler` 和 `configure_logging()`；在 `monobase.common` 中导出日志能力；新增 `tests/common/test_logging.py`；新增 `docs/logging-api.md`；将 `loguru` 加入依赖并更新 README、项目技术文档和 `uv.lock`。
- Result: 应用启动时可通过 `configure_logging(LoggingConfig(...))` 统一配置 Loguru 控制台/文件 sink，并接管标准库 logging、Uvicorn 和 FastAPI 日志。
- Verification: 运行 `uv sync --extra test` 成功；运行 `uv run pytest tests/common/test_logging.py -q`，结果为 `5 passed in 0.05s`；运行 `uv run pytest -q`，结果为 `38 passed in 0.19s`；运行 `find src examples tests -name '*.py' -print0 | xargs -0 uv run python -m py_compile` 成功；运行 `uv run python examples/llm/check_prompt_templates.py` 成功。

## 2026-06-23 16:45 CST - 移除日志模块旧签名兼容入口

- Request: 用户明确不需要考虑旧的兼容问题。
- Actions: 删除 `startup_logging()` 兼容函数及其公共导出，移除对应测试用例，并清理 README、Logging API 文档和项目技术文档中的旧入口描述。
- Result: `monobase.common.logging` 现在只保留 `LoggingConfig`、`configure_logging()` 和 `InterceptHandler` 这组新 API。
- Verification: 运行 `uv run pytest tests/common/test_logging.py -q`，结果为 `4 passed in 0.07s`；运行 `uv run pytest -q`，结果为 `37 passed in 0.25s`；运行 `find src examples tests -name '*.py' -print0 | xargs -0 uv run python -m py_compile` 成功；使用 `rg` 确认面向用户文档和代码中无 `startup_logging`、旧签名或兼容入口残留。

## 2026-06-24 08:43 CST - 新增通用数据库访问模块

- Request: 用户需要一个可复用的数据库访问通用模块，覆盖 MySQL、Neo4j、PostgreSQL，并提供类似原有 `BaseRepo` 的基础数据库交互操作。
- Actions: 新增 `src/monobase/db/` 包，实现 SQLAlchemy async 配置、session 工具、`BaseSQLRepo`、`MySQLRepo`、`PostgresRepo`、`AsyncNeo4jRepo` 和依赖异常；新增 `docs/db-api.md`、`examples/db/` 示例、`tests/db/` 轻量测试；在 `pyproject.toml` 和 `setup.cfg` 增加 `db` 可选依赖组并更新 `uv.lock`；更新 README 和项目技术文档。
- Result: 业务可通过 `monobase.db` 使用关系型数据库通用 CRUD、MySQL/PostgreSQL upsert、Neo4j 节点/关系基础操作和事务型 session scope。
- Verification: 运行 `uv lock` 成功；运行 `uv run pytest -q`，结果为 `42 passed in 0.32s`；运行 `find src examples tests -name '*.py' -print0 | xargs -0 uv run python -m py_compile` 成功。
- Follow-ups: 后续可使用真实 MySQL、PostgreSQL、Neo4j 测试实例补充集成测试，特别是 upsert 方言行为和 Neo4j 写事务行为。

## 2026-06-24 08:53 CST - 数据库模块支持同步和异步双模式

- Request: 用户要求所有数据库都同时支持同步或异步，并根据传入参数决定。
- Actions: 为 SQL repo 增加 `BaseSyncSQLRepo`、`SyncMySQLRepo`、`SyncPostgresRepo` 和 `create_sql_repo(async_mode=...)`；为 SQLAlchemy 连接层增加同步 engine/session factory、`sync_session_scope()` 和可切换的 `session_scope(async_mode=...)`；为 Neo4j 增加同步 driver、`SyncNeo4jRepo` 和 `create_neo4j_repo(async_mode=...)`；更新公开导出、可选依赖、README、DB API 文档、示例和测试。
- Result: MySQL、PostgreSQL 和 Neo4j 都可以通过 `async_mode=True/False` 选择同步或异步访问方式，旧的 `BaseSQLRepo`、`MySQLRepo`、`PostgresRepo` 继续作为异步别名可用。
- Verification: 运行 `uv lock` 成功；运行 `uv run pytest -q`，结果为 `50 passed in 0.28s`；运行 `find src examples tests -name '*.py' -print0 | xargs -0 uv run python -m py_compile` 成功。
- Follow-ups: 后续可补真实数据库集成测试，分别覆盖同步和异步连接、事务回滚、upsert 与 Neo4j 写事务。

## 2026-07-03 14:24 CST - 评估是否新增通用多线程模块

- Request: 用户询问是否有必要新增一个多线程的通用模块。
- Actions: 检索项目中 `thread`、`concurrent`、`asyncio`、`executor`、`parallel`、`batch` 等并发相关用法，阅读 `monobase.llm`、`monobase.common.retry`、`monobase.db` 和项目文档中的同步/异步边界。
- Result: 建议现阶段暂不新增独立多线程通用模块；当前项目更适合延续同步/异步显式分离的设计，只有出现多个模块重复实现有界并发、结果保序、失败收集、取消/超时和批处理限流时，再抽象轻量并发 helper。
- Verification: 未运行测试；本次为架构评估与文档记录。

## 2026-07-10 20:23 CST - 评估 LLM API 流式调用模式

- Request: 用户要求评估当前项目中是否有 LLM 的 API 调用流式模式。
- Actions: 检索 LLM、streaming、SSE、`httpx` 调用相关代码，阅读 `src/monobase/llm/clients.py`、`config.py`、Qwen streaming 示例、LLM API 文档和对应测试。
- Result: 确认 `TextLLMClient` 已实现真实流式调用：`invoke(stream=True)` 会转入 `invoke_stream()`，通过 `httpx.Client.stream()` 向 OpenAI-compatible `chat/completions` 发送 `stream: true` payload，并逐行解析 SSE `data:` chunk 返回文本 delta。
- Verification: 未运行测试；本次仅进行代码评估和文档记录。
