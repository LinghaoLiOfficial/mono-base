import json

import httpx
import pytest

from monobase.llm import (
    APIRequestError,
    ConfigurationError,
    EmbeddingLLMClient,
    LLMClientFactory,
    LLMConfig,
    ModelResponseError,
    ModelType,
    PromptTemplate,
    SchemaValidationError,
    TextLLMClient,
)


def make_config(model_type=ModelType.TEXT):
    return LLMConfig(
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key="test-key",
        model="qwen-plus",
        model_type=model_type,
    )


def test_missing_api_key_raises():
    with pytest.raises(ConfigurationError):
        LLMConfig(base_url="https://example.test/v1", api_key="", model="qwen-plus", model_type="text")


def test_factory_creates_text_and_embedding_clients():
    text_client = LLMClientFactory.create(make_config(ModelType.TEXT))
    embedding_client = LLMClientFactory.create(make_config(ModelType.EMBEDDING))

    assert isinstance(text_client, TextLLMClient)
    assert isinstance(embedding_client, EmbeddingLLMClient)
    text_client.close()
    embedding_client.close()


def test_text_invoke_renders_and_validates_json_response():
    template = PromptTemplate(
        name="summary",
        template_text="Summarize {{ user_input }}",
        input_schema={
            "type": "object",
            "required": ["user_input"],
            "properties": {"user_input": {"type": "string"}},
        },
        schema={
            "type": "object",
            "required": ["summary"],
            "properties": {"summary": {"type": "string"}},
        },
    )

    def handler(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content)
        assert payload["model"] == "qwen-plus"
        assert payload["messages"][0]["content"] == "Summarize abc"
        assert payload["enable_thinking"] is False
        return httpx.Response(200, json={"choices": [{"message": {"content": '{"summary": "ok"}'}}]})

    client = TextLLMClient(config=make_config(), http_client=httpx.Client(transport=httpx.MockTransport(handler)))

    assert client.invoke(prompt_template=template, variables={"user_input": "abc"}) == {"summary": "ok"}


def test_text_invoke_validates_prompt_input_before_request():
    template = PromptTemplate(
        name="summary",
        template_text="Summarize {{ user_input }}",
        input_schema={
            "type": "object",
            "required": ["user_input"],
            "properties": {"user_input": {"type": "string", "minLength": 1}},
        },
        schema={"type": "object"},
    )

    def handler(_: httpx.Request) -> httpx.Response:
        raise AssertionError("API should not be called when prompt input is invalid")

    client = TextLLMClient(config=make_config(), http_client=httpx.Client(transport=httpx.MockTransport(handler)))

    with pytest.raises(SchemaValidationError):
        client.invoke(prompt_template=template, variables={"user_input": ""})


def test_text_invoke_can_skip_prompt_input_validation():
    template = PromptTemplate(
        name="summary",
        template_text="Summarize {{ user_input }}",
        input_schema={
            "type": "object",
            "required": ["user_input"],
            "properties": {"user_input": {"type": "string", "minLength": 1}},
        },
        schema={"type": "object"},
    )

    def handler(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content)
        assert payload["messages"][0]["content"] == "Summarize "
        return httpx.Response(200, json={"choices": [{"message": {"content": '{"summary": "ok"}'}}]})

    client = TextLLMClient(config=make_config(), http_client=httpx.Client(transport=httpx.MockTransport(handler)))

    assert client.invoke(prompt_template=template, variables={"user_input": ""}, validate_input=False) == {
        "summary": "ok"
    }


def test_text_invoke_invalid_model_json_raises():
    template = PromptTemplate(name="summary", template_text="Summarize {{ user_input }}", schema={"type": "object"})

    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"choices": [{"message": {"content": "not json"}}]})

    client = TextLLMClient(config=make_config(), http_client=httpx.Client(transport=httpx.MockTransport(handler)))

    with pytest.raises(ModelResponseError):
        client.invoke(prompt_template=template, variables={"user_input": "abc"})


def test_text_invoke_schema_validation_raises():
    template = PromptTemplate(
        name="summary",
        template_text="Summarize {{ user_input }}",
        schema={
            "type": "object",
            "required": ["summary"],
            "properties": {"summary": {"type": "string"}},
        },
    )

    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"choices": [{"message": {"content": '{"summary": 1}'}}]})

    client = TextLLMClient(config=make_config(), http_client=httpx.Client(transport=httpx.MockTransport(handler)))

    with pytest.raises(SchemaValidationError):
        client.invoke(prompt_template=template, variables={"user_input": "abc"})


def test_text_invoke_can_skip_output_validation_and_return_raw_text():
    template = PromptTemplate(
        name="summary",
        template_text="Summarize {{ user_input }}",
        schema={
            "type": "object",
            "required": ["summary"],
            "properties": {"summary": {"type": "string"}},
        },
    )

    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"choices": [{"message": {"content": "not json"}}]})

    client = TextLLMClient(config=make_config(), http_client=httpx.Client(transport=httpx.MockTransport(handler)))

    assert (
        client.invoke(prompt_template=template, variables={"user_input": "abc"}, validate_output=False) == "not json"
    )


def test_text_http_error_raises():
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(500, text="failed")

    client = TextLLMClient(config=make_config(), http_client=httpx.Client(transport=httpx.MockTransport(handler)))

    with pytest.raises(APIRequestError):
        client.invoke(messages=[{"role": "user", "content": "hello"}])


def test_embedding_invoke_single_and_list():
    def handler(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content)
        assert payload["input"] == ["a", "b"]
        return httpx.Response(
            200,
            json={
                "data": [
                    {"index": 1, "embedding": [0.3, 0.4]},
                    {"index": 0, "embedding": [0.1, 0.2]},
                ]
            },
        )

    client = EmbeddingLLMClient(
        config=make_config(ModelType.EMBEDDING),
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
    )

    assert client.invoke(["a", "b"]) == [[0.1, 0.2], [0.3, 0.4]]


def test_streaming_invocation_yields_chunks():
    lines = [
        b'data: {"choices":[{"delta":{"content":"hel"}}]}\n',
        b'data: {"choices":[{"delta":{"content":"lo"}}]}\n',
        b"data: [DONE]\n",
    ]

    def handler(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content)
        assert payload["stream"] is True
        return httpx.Response(200, content=b"".join(lines))

    client = TextLLMClient(config=make_config(), http_client=httpx.Client(transport=httpx.MockTransport(handler)))

    assert list(client.invoke(messages=[{"role": "user", "content": "hello"}], stream=True)) == ["hel", "lo"]

